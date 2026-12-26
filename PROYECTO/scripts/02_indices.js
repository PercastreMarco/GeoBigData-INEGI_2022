// Índices del proyecto en mongosh. Definiciones tomadas de:
//   PROYECTO/indices/crear_indices.py, PROYECTO/geoespacial/01_crear_indice_geo.py, PROYECTO/busqueda/01_busqueda_texto.py
//   y PROYECTO/analisis/02_prioritarias.py
// Es seguro repetirlo: createIndex con el mismo nombre y la misma definición no hace nada.
// Uso (raíz del repo):  mongosh "<MONGODB_URI>" --file PROYECTO/scripts/02_indices.js
// Con --borrar:         mongosh "<MONGODB_URI>" --eval "var BORRAR=true" --file PROYECTO/scripts/02_indices.js

const bd = db.getSiblingDB("proyecto_gto");
const borrar = (typeof BORRAR !== "undefined") && BORRAR === true;

const INDICES = [
  // Consulta A: ranking de manzanas por municipio y tasa de inasistencia preescolar
  { col: "manzanas", name: "manz_mun_edu4R_desc_id_pob1",
    keys: { municipio: 1, "variables.EDU4_R": -1, _id: 1, "variables.POB1": 1 } },
  // Consultas B1 a B3 y G1/G2: escuelas por nivel y ubicación ($near, $geoNear, $geoWithin)
  { col: "escuelas", name: "esc_nivel_ubic_2dsphere",
    keys: { nivel: 1, ubicacion: "2dsphere" } },
  // Consulta C: manzanas de un municipio con una variable suprimida
  { col: "manzanas", name: "manz_mun_suprimidas_id",
    keys: { municipio: 1, variables_suprimidas: 1, _id: 1 } },
  // G3: manzanas dentro de un círculo o polígono ($geoWithin sobre el centroide)
  { col: "manzanas", name: "manz_centroide_2dsphere",
    keys: { centroide: "2dsphere" } },
  // Pregunta 5: búsqueda de texto sobre nombre_busqueda (campo derivado: minúsculas, sin acentos)
  { col: "escuelas", name: "esc_nombre_busq_texto",
    keys: { nombre_busqueda: "text" }, opts: { default_language: "spanish" } },
  // Consulta D (pregunta 4): 50 manzanas prioritarias de un municipio (igualdad, orden, _id)
  { col: "manzanas", name: "manz_mun_riesgo_desc_id",
    keys: { municipio: 1, "riesgo.indice": -1, _id: 1 } },
];

for (const ix of INDICES) {
  const existentes = bd.getCollection(ix.col).getIndexes().map(i => i.name);
  if (borrar) {
    if (existentes.includes(ix.name)) {
      bd.getCollection(ix.col).dropIndex(ix.name);
      print("borrado: " + ix.col + "." + ix.name);
    } else {
      print("no existía: " + ix.col + "." + ix.name);
    }
  } else {
    const r = bd.getCollection(ix.col).createIndex(ix.keys, Object.assign({ name: ix.name }, ix.opts || {}));
    print((existentes.includes(ix.name) ? "ya existía: " : "creado:     ") + ix.col + "." + ix.name + "  " + JSON.stringify(ix.keys));
  }
}

print("\ngetIndexes():");
for (const col of ["manzanas", "escuelas"]) {
  for (const i of bd.getCollection(col).getIndexes()) {
    print("  " + col.padEnd(9) + " " + i.name.padEnd(32) + " " + JSON.stringify(i.key));
  }
}
