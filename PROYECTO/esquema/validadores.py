"""Validadores $jsonSchema de la base `proyecto_gto` (modelo de 01_problema_y_modelo.md).

Idempotente: `aplicar(db)` crea la colección con su validador o, si ya existe, lo actualiza
con collMod. Los índices NO se crean aquí: viven en PROYECTO/indices/ para poder medir las
consultas antes y después.

Decisiones que el validador hace cumplir (cada una tiene un caso inválido en la prueba):
- `_id` de manzana: 16 caracteres que empiezan con 11 (Guanajuato). El carácter 13 es el último de la
  clave de AGEB y puede ser un dígito o la letra A (corregido tras la primera carga: 5,660 manzanas con A
  fueron rechazadas por una regla mía que exigía solo dígitos).
- `municipio`: clave de 001 a 046.
- coordenadas dentro de un rectángulo que rodea a Guanajuato, en orden [lon, lat].
  [PENDIENTE: ajustar el rectángulo con los mínimos y máximos reales de los datos.]
- variables: números no negativos (los códigos de supresión −6 y −7 NO entran a `variables`;
  van en `variables_suprimidas`). Relativas de 0 a 100, salvo los promedios EDU49_R a EDU51_R.
- sin campos no declarados: así un campo de contacto del DENUE (teléfono, correo, web, razón
  social) es rechazado en lugar de cargarse por accidente.
"""
NUM = ["int", "long", "double", "decimal"]
ENTERO = ["int", "long"]

MUNICIPIO = r"^0(0[1-9]|[1-3][0-9]|4[0-6])$"
LON = (-102.5, -99.0)
LAT = (19.5, 22.2)

NIVELES_ESCUELA = ["preescolar", "primaria", "secundaria", "media_superior",
                   "superior", "mixta", "especial", "otro"]
ESTRATOS_PERSONAL = ["0 a 5 personas", "6 a 10 personas", "11 a 30 personas", "31 a 50 personas",
                     "51 a 100 personas", "101 a 250 personas", "251 y más personas"]


def _punto():
    return {"bsonType": "object", "required": ["type", "coordinates"],
            "additionalProperties": False,
            "properties": {
                "type": {"enum": ["Point"]},
                "coordinates": {"bsonType": "array", "minItems": 2, "maxItems": 2,
                                "items": [{"bsonType": "double", "minimum": LON[0], "maximum": LON[1]},
                                          {"bsonType": "double", "minimum": LAT[0], "maximum": LAT[1]}]}}}


def _poligono():
    return {"bsonType": "object", "required": ["type", "coordinates"],
            "properties": {"type": {"enum": ["Polygon", "MultiPolygon"]},
                           "coordinates": {"bsonType": "array", "minItems": 1}}}


VARIABLES = {
    "bsonType": "object",
    "patternProperties": {
        # relativas: porcentaje 0-100 (salvo los promedios de escolaridad, en años)
        r"^(?!EDU(49|50|51)_R$)[A-Z]+[0-9]+_R$": {"bsonType": NUM, "minimum": 0, "maximum": 100},
        r"^EDU(49|50|51)_R$": {"bsonType": NUM, "minimum": 0, "maximum": 30},
        # absolutas: conteos
        r"^[A-Z]+[0-9]+$": {"bsonType": NUM, "minimum": 0},
    },
    "additionalProperties": False,
}

NIVEL_COBERTURA = {
    "bsonType": "object", "required": ["radio_m", "n_en_radio"], "additionalProperties": False,
    "properties": {
        "radio_m": {"bsonType": ENTERO, "minimum": 1},
        "n_en_radio": {"bsonType": ENTERO, "minimum": 0},
        "mas_cercana": {
            "bsonType": "object", "required": ["escuela_id", "dist_m"], "additionalProperties": False,
            "properties": {"escuela_id": {"bsonType": "string"},
                           "dist_m": {"bsonType": NUM, "minimum": 0}}},
        # sensibilidad de la decisión 17: escuelas de varios niveles (nivel "mixta") cercanas
        "mixta": {
            "bsonType": "object", "required": ["n_en_radio", "dist_m"], "additionalProperties": False,
            "properties": {"n_en_radio": {"bsonType": ENTERO, "minimum": 0},
                           "dist_m": {"bsonType": NUM, "minimum": 0}}}}}

VALIDADORES = {
    "manzanas": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["_id", "entidad", "municipio", "centroide", "variables", "meta"],
        "additionalProperties": False,
        "properties": {
            "_id": {"bsonType": "string", "pattern": r"^11[0-9]{10}[0-9A][0-9]{3}$"},
            "entidad": {"bsonType": "string", "pattern": r"^11$"},
            "municipio": {"bsonType": "string", "pattern": MUNICIPIO},
            "localidad": {"bsonType": "string", "pattern": r"^[0-9]{4}$"},
            "ageb": {"bsonType": "string", "pattern": r"^[0-9]{3}[0-9A]$"},
            "centroide": _punto(),
            "geometria": _poligono(),
            "variables": VARIABLES,
            "variables_suprimidas": {"bsonType": "array", "uniqueItems": True,
                                     "items": {"bsonType": "string",
                                               "pattern": r"^[A-Z]+[0-9]+(_R)?$"}},
            "cobertura_escolar": {
                "bsonType": "object", "additionalProperties": False,
                "properties": {"preescolar": NIVEL_COBERTURA, "primaria": NIVEL_COBERTURA,
                               "secundaria": NIVEL_COBERTURA}},
            "riesgo": {"bsonType": "object", "required": ["indice", "version"],
                       "additionalProperties": False,
                       "properties": {"indice": {"bsonType": NUM, "minimum": 0, "maximum": 1},
                                      "indice_min": {"bsonType": NUM, "minimum": 0, "maximum": 1},
                                      "indice_max": {"bsonType": NUM, "minimum": 0, "maximum": 1},
                                      "version": {"bsonType": "string", "minLength": 1},
                                      "corrida_id": {"bsonType": "string"},
                                      "componentes": {
                                          "bsonType": "object", "additionalProperties": False,
                                          "properties": {k: {"bsonType": NUM, "minimum": 0, "maximum": 1}
                                                         for k in ("exposicion", "frecuencia", "lejania",
                                                                   "vulnerabilidad")}}}},
            "meta": {"bsonType": "object", "required": ["fuente", "carga"],
                     "additionalProperties": False,
                     "properties": {"fuente": {"bsonType": "string"},
                                    "carga": {"bsonType": "date"}}},
        }}},
    "escuelas": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["_id", "nombre", "scian", "nivel", "sostenimiento", "ubicacion",
                     "municipio", "meta"],
        "additionalProperties": False,
        "properties": {
            "_id": {"bsonType": "string", "minLength": 1},
            "nombre": {"bsonType": "string", "minLength": 1},
            "nombre_busqueda": {"bsonType": "string", "pattern": r"^[a-z0-9]+( [a-z0-9]+)*$"},
            "scian": {"bsonType": "object", "required": ["sector", "rama", "clase"],
                      "additionalProperties": False,
                      "properties": {"sector": {"bsonType": "string", "pattern": r"^61$"},
                                     "rama": {"bsonType": "string", "pattern": r"^61[0-9]{2}$"},
                                     "clase": {"bsonType": "string", "pattern": r"^61[0-9]{4}$"}}},
            "nivel": {"enum": NIVELES_ESCUELA},
            "sostenimiento": {"enum": ["publico", "privado"]},
            "per_ocu": {"enum": ESTRATOS_PERSONAL},
            "ubicacion": _punto(),
            "municipio": {"bsonType": "string", "pattern": MUNICIPIO},
            "manzana_id": {"bsonType": "string", "pattern": r"^11[0-9]{10}[0-9A][0-9]{3}$"},
            "meta": {"bsonType": "object", "required": ["fuente", "corte"],
                     "additionalProperties": False,
                     "properties": {"fuente": {"bsonType": "string"},
                                    "corte": {"bsonType": "date"}}},
        }}},
    "municipios": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["_id", "nombre", "entidad"],
        "additionalProperties": False,
        "properties": {
            "_id": {"bsonType": "string", "pattern": MUNICIPIO},
            "nombre": {"bsonType": "string", "minLength": 1},
            "entidad": {"bsonType": "string", "pattern": r"^11$"},
            "agregados": {"bsonType": "object"},
        }}},
}


def aplicar(db, sufijo=""):
    """Crea o actualiza las colecciones con su validador. `sufijo` permite probar en
    colecciones paralelas (p. ej. "_prueba") sin tocar las reales."""
    existentes = set(db.list_collection_names())
    for nombre, validador in VALIDADORES.items():
        col = nombre + sufijo
        if col in existentes:
            db.command("collMod", col, validator=validador,
                       validationLevel="strict", validationAction="error")
        else:
            db.create_collection(col, validator=validador,
                                 validationLevel="strict", validationAction="error")
