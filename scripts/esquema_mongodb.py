"""Validadores $jsonSchema e índices de la base `geobigdata_inegi`.
Implementa docs/ESQUEMA_MONGODB.md (secciones 3 y 4). Idempotente: se puede
ejecutar varias veces (crea la colección o actualiza su validador con collMod).
"""
from pymongo import ASCENDING, GEOSPHERE

NUM = ["int", "long", "double", "decimal"]
ENT = {"bsonType": "object", "required": ["clave"],
       "properties": {"clave": {"bsonType": "string"}}}


def _geom(tipos, extra=None):
    g = {"bsonType": "object", "required": ["type", "coordinates"],
         "properties": {"type": {"enum": tipos},
                        "coordinates": {"bsonType": "array", "minItems": 1}}}
    if extra:
        g["properties"]["coordinates"].update(extra)
    return g


VALIDADORES = {
    "manzanas_scince": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["_id", "entidad", "variables", "fuente", "geometria"],
        "properties": {
            "_id": {"bsonType": "string"},
            "entidad": ENT,
            "variables": {
                "bsonType": "object",
                # valores crudos de INEGI: los negativos (-6, -8, -9) son códigos de supresión y se conservan;
                # los nulos se omiten. La limpieza se aplica al analizar, no al cargar.
                "patternProperties": {"^[A-Z0-9_]+$": {"bsonType": NUM}},
                "additionalProperties": False},
            "fuente": {"bsonType": "object", "required": ["nombre", "anio"],
                       "properties": {"nombre": {"bsonType": "string"},
                                      "anio": {"bsonType": ["int", "long"]}}},
            "geometria": _geom(["Polygon", "MultiPolygon"]),
        }}},
    "denue_negocios": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["_id", "entidad", "actividad", "fuente", "geometria"],
        "properties": {
            "_id": {"bsonType": "string"},
            "entidad": ENT,
            "nombre": {"bsonType": "string"},
            "actividad": {
                "bsonType": "object", "required": ["sector", "rama", "clase"],
                "properties": {
                    "sector": {"bsonType": "string", "minLength": 2, "maxLength": 2},
                    "rama": {"bsonType": "string", "minLength": 3, "maxLength": 3},
                    "clase": {"bsonType": "string", "minLength": 6, "maxLength": 6},
                    "nombre": {"bsonType": "string"}}},
            "fuente": {"bsonType": "object", "required": ["nombre", "corte"],
                       "properties": {"nombre": {"bsonType": "string"},
                                      "corte": {"bsonType": "date"}}},
            "geometria": _geom(["Point"], {"minItems": 2, "maxItems": 2,
                                           "items": {"bsonType": ["double", "int"]}}),
        }}},
    "corridas": {"$jsonSchema": {
        "bsonType": "object", "required": ["_id", "creada_en", "config"],
        "properties": {
            "_id": {"bsonType": "string"},
            "creada_en": {"bsonType": "date"},
            "config": {"bsonType": "object",
                       "required": ["variables", "k_clusters", "radio_buffer_metros"],
                       "properties": {
                           "variables": {"bsonType": "array", "minItems": 1},
                           "k_clusters": {"bsonType": ["int", "long"], "minimum": 2},
                           "radio_buffer_metros": {"bsonType": NUM, "minimum": 0}}}}}},
    "resultados_manzanas": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["_id", "corrida_id", "cvegeo", "features", "cluster", "n_amenidad"],
        "properties": {
            "corrida_id": {"bsonType": "string"}, "cvegeo": {"bsonType": "string"},
            "features": {"bsonType": "object"},
            "cluster": {"bsonType": ["int", "long"], "minimum": -1},   # -1 = excluida del KMeans (sin dato)
            "suprimidas": {"bsonType": ["int", "long"], "minimum": 0},
            "n_amenidad": {"bsonType": ["int", "long"], "minimum": 0}}}},
    "resultados_clusters": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["_id", "corrida_id", "cluster", "conteo", "medias"],
        "properties": {
            "corrida_id": {"bsonType": "string"},
            "cluster": {"bsonType": ["int", "long"], "minimum": 0},
            "conteo": {"bsonType": ["int", "long"], "minimum": 0},
            "medias": {"bsonType": "object"}}}},
}

INDICES = {
    "denue_negocios": [([("actividad.clase", ASCENDING), ("geometria", GEOSPHERE)], "clase_geo")],
    "manzanas_scince": [([("geometria", GEOSPHERE)], "geometria_2dsphere")],
    "resultados_manzanas": [([("corrida_id", ASCENDING), ("cluster", ASCENDING)], "corrida_cluster")],
    "resultados_clusters": [([("corrida_id", ASCENDING), ("cluster", ASCENDING)], "corrida_cluster")],
}


def crear_colecciones(db):
    existentes = set(db.list_collection_names())
    for nombre, validador in VALIDADORES.items():
        opciones = dict(validator=validador, validationLevel="strict", validationAction="error")
        if nombre in existentes:
            db.command("collMod", nombre, **opciones)
            print(f"  validador actualizado: {nombre}")
        else:
            db.create_collection(nombre, **opciones)
            print(f"  colección creada: {nombre}")


def crear_indices(db, colecciones=None):
    for nombre, lista in INDICES.items():
        if colecciones and nombre not in colecciones:
            continue
        for claves, nombre_indice in lista:
            db[nombre].create_index(claves, name=nombre_indice)
            print(f"  índice listo: {nombre}.{nombre_indice}")
