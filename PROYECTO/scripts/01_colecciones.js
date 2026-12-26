// Colecciones de proyecto_gto con su validador $jsonSchema, en mongosh.
// Traducción de PROYECTO/esquema/validadores.py (misma lógica: validationLevel "strict", validationAction "error").
// Los índices NO se crean aquí: están en 02_indices.js.
//
// Por seguridad, si la colección ya existe NO se toca. Para actualizar su validador (collMod) agrega ACTUALIZAR=true:
//   mongosh "<MONGODB_URI>" --file PROYECTO/scripts/01_colecciones.js
//   mongosh "<MONGODB_URI>" --eval "var ACTUALIZAR=true" --file PROYECTO/scripts/01_colecciones.js
// Para probar en colecciones paralelas sin tocar las reales:  --eval "var SUFIJO='_prueba'"

const bd = db.getSiblingDB("proyecto_gto");
const actualizar = (typeof ACTUALIZAR !== "undefined") && ACTUALIZAR === true;
const sufijo = (typeof SUFIJO !== "undefined") ? SUFIJO : "";

const NUM = ["int", "long", "double", "decimal"];
const ENTERO = ["int", "long"];
const MUNICIPIO = "^0(0[1-9]|[1-3][0-9]|4[0-6])$";
const LON = [-102.5, -99.0];
const LAT = [19.5, 22.2];
const ID_MANZANA = "^11[0-9]{10}[0-9A][0-9]{3}$";   // el carácter 13 puede ser la letra A

const NIVELES_ESCUELA = ["preescolar", "primaria", "secundaria", "media_superior", "superior", "mixta", "especial", "otro"];
const ESTRATOS_PERSONAL = ["0 a 5 personas", "6 a 10 personas", "11 a 30 personas", "31 a 50 personas",
                           "51 a 100 personas", "101 a 250 personas", "251 y más personas"];

const punto = () => ({
  bsonType: "object", required: ["type", "coordinates"], additionalProperties: false,
  properties: {
    type: { enum: ["Point"] },
    coordinates: { bsonType: "array", minItems: 2, maxItems: 2,
      items: [{ bsonType: "double", minimum: LON[0], maximum: LON[1] },
              { bsonType: "double", minimum: LAT[0], maximum: LAT[1] }] } } });

const poligono = () => ({
  bsonType: "object", required: ["type", "coordinates"],
  properties: { type: { enum: ["Polygon", "MultiPolygon"] }, coordinates: { bsonType: "array", minItems: 1 } } });

// Variables: relativas de 0 a 100 (salvo EDU49_R a EDU51_R, en años); absolutas: conteos no negativos.
// Los códigos de supresión −6 y −7 no entran a `variables`: van en `variables_suprimidas`.
const VARIABLES = {
  bsonType: "object",
  patternProperties: {
    "^(?!EDU(49|50|51)_R$)[A-Z]+[0-9]+_R$": { bsonType: NUM, minimum: 0, maximum: 100 },
    "^EDU(49|50|51)_R$": { bsonType: NUM, minimum: 0, maximum: 30 },
    "^[A-Z]+[0-9]+$": { bsonType: NUM, minimum: 0 },
  },
  additionalProperties: false,
};

const NIVEL_COBERTURA = {
  bsonType: "object", required: ["radio_m", "n_en_radio"], additionalProperties: false,
  properties: {
    radio_m: { bsonType: ENTERO, minimum: 1 },
    n_en_radio: { bsonType: ENTERO, minimum: 0 },
    mas_cercana: { bsonType: "object", required: ["escuela_id", "dist_m"], additionalProperties: false,
      properties: { escuela_id: { bsonType: "string" }, dist_m: { bsonType: NUM, minimum: 0 } } },
    mixta: { bsonType: "object", required: ["n_en_radio", "dist_m"], additionalProperties: false,
      properties: { n_en_radio: { bsonType: ENTERO, minimum: 0 }, dist_m: { bsonType: NUM, minimum: 0 } } },
  } };

const componentes = {};
for (const k of ["exposicion", "frecuencia", "lejania", "vulnerabilidad"]) {
  componentes[k] = { bsonType: NUM, minimum: 0, maximum: 1 };
}

const VALIDADORES = {
  manzanas: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "entidad", "municipio", "centroide", "variables", "meta"],
    additionalProperties: false,
    properties: {
      _id: { bsonType: "string", pattern: ID_MANZANA },
      entidad: { bsonType: "string", pattern: "^11$" },
      municipio: { bsonType: "string", pattern: MUNICIPIO },
      localidad: { bsonType: "string", pattern: "^[0-9]{4}$" },
      ageb: { bsonType: "string", pattern: "^[0-9]{3}[0-9A]$" },
      centroide: punto(),
      geometria: poligono(),
      variables: VARIABLES,
      variables_suprimidas: { bsonType: "array", uniqueItems: true,
        items: { bsonType: "string", pattern: "^[A-Z]+[0-9]+(_R)?$" } },
      cobertura_escolar: { bsonType: "object", additionalProperties: false,
        properties: { preescolar: NIVEL_COBERTURA, primaria: NIVEL_COBERTURA, secundaria: NIVEL_COBERTURA } },
      riesgo: { bsonType: "object", required: ["indice", "version"], additionalProperties: false,
        properties: {
          indice: { bsonType: NUM, minimum: 0, maximum: 1 },
          indice_min: { bsonType: NUM, minimum: 0, maximum: 1 },
          indice_max: { bsonType: NUM, minimum: 0, maximum: 1 },
          version: { bsonType: "string", minLength: 1 },
          corrida_id: { bsonType: "string" },
          componentes: { bsonType: "object", additionalProperties: false, properties: componentes } } },
      meta: { bsonType: "object", required: ["fuente", "carga"], additionalProperties: false,
        properties: { fuente: { bsonType: "string" }, carga: { bsonType: "date" } } },
    } } },
  escuelas: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nombre", "scian", "nivel", "sostenimiento", "ubicacion", "municipio", "meta"],
    additionalProperties: false,
    properties: {
      _id: { bsonType: "string", minLength: 1 },
      nombre: { bsonType: "string", minLength: 1 },
      nombre_busqueda: { bsonType: "string", pattern: "^[a-z0-9]+( [a-z0-9]+)*$" },
      scian: { bsonType: "object", required: ["sector", "rama", "clase"], additionalProperties: false,
        properties: { sector: { bsonType: "string", pattern: "^61$" },
                      rama: { bsonType: "string", pattern: "^61[0-9]{2}$" },
                      clase: { bsonType: "string", pattern: "^61[0-9]{4}$" } } },
      nivel: { enum: NIVELES_ESCUELA },
      sostenimiento: { enum: ["publico", "privado"] },
      per_ocu: { enum: ESTRATOS_PERSONAL },
      ubicacion: punto(),
      municipio: { bsonType: "string", pattern: MUNICIPIO },
      manzana_id: { bsonType: "string", pattern: ID_MANZANA },
      meta: { bsonType: "object", required: ["fuente", "corte"], additionalProperties: false,
        properties: { fuente: { bsonType: "string" }, corte: { bsonType: "date" } } },
    } } },
  municipios: { $jsonSchema: {
    bsonType: "object",
    required: ["_id", "nombre", "entidad"],
    additionalProperties: false,
    properties: {
      _id: { bsonType: "string", pattern: MUNICIPIO },
      nombre: { bsonType: "string", minLength: 1 },
      entidad: { bsonType: "string", pattern: "^11$" },
      agregados: { bsonType: "object" },
    } } },
};

const existentes = bd.getCollectionNames();
for (const [nombre, validador] of Object.entries(VALIDADORES)) {
  const col = nombre + sufijo;
  if (!existentes.includes(col)) {
    bd.createCollection(col, { validator: validador, validationLevel: "strict", validationAction: "error" });
    print("creada:        " + col);
  } else if (actualizar) {
    bd.runCommand({ collMod: col, validator: validador, validationLevel: "strict", validationAction: "error" });
    print("actualizada:   " + col + " (collMod)");
  } else {
    print("ya existía:    " + col + " (sin cambios; usa ACTUALIZAR=true para aplicar el validador)");
  }
}

print("\nValidador vigente:");
for (const nombre of Object.keys(VALIDADORES)) {
  const c = bd.getCollectionInfos({ name: nombre + sufijo })[0];
  if (!c) { print("  " + (nombre + sufijo).padEnd(12) + " no existe"); continue; }
  const o = c.options || {};
  print("  " + c.name.padEnd(12) + " nivel=" + o.validationLevel + " acción=" + o.validationAction +
        " campos=" + Object.keys((o.validator && o.validator.$jsonSchema && o.validator.$jsonSchema.properties) || {}).length);
}
