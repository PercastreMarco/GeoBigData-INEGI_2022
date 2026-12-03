"""Documentos sintéticos del proyecto: válidos e inválidos, para probar los validadores.

No contienen información real: identificadores, nombres y valores son inventados (los nombres de
municipio son claves geográficas públicas). Todo documento lleva `meta.fuente = "SINTETICO"`.
Determinista: la misma semilla produce siempre los mismos documentos.
"""
import copy
import random
from datetime import datetime

SEMILLA = 7
CARGA = datetime(2026, 12, 1)
CORTE = datetime(2022, 5, 1)

# [PENDIENTE: verificar contra el catálogo de municipios de INEGI; las otras 43 claves faltan]
MUNICIPIOS = [("007", "Celaya"), ("017", "Irapuato"), ("020", "León")]

# clase SCIAN -> (nivel, sostenimiento); el último dígito de la clase indica sostenimiento
CLASES = {"611112": ("preescolar", "publico"), "611111": ("preescolar", "privado"),
          "611122": ("primaria", "publico"), "611121": ("primaria", "privado"),
          "611132": ("secundaria", "publico"), "611131": ("secundaria", "privado"),
          "611162": ("media_superior", "publico"), "611171": ("mixta", "privado")}


def _manzana(rng, i):
    mun = MUNICIPIOS[i % len(MUNICIPIOS)][0]
    loc = f"{1 + i % 3:04d}"
    ageb = f"{100 + i:03d}" + ("A" if i % 4 == 0 else str(i % 10))   # tres dígitos y un dígito o A
    _id = f"11{mun}{loc}{ageb}{i + 1:03d}"   # 2 + 3 + 4 + 4 + 3 = 16 dígitos
    suprimidas = sorted(rng.sample(["EDU10", "EDU10_R", "ECO25_R", "EDU16_R"], k=rng.randint(0, 2)))
    variables = {
        "POB1": rng.randint(5, 400),
        "EDU4_R": round(rng.uniform(0, 100), 1),
        "EDU40_R": round(rng.uniform(10, 90), 1),
        "EDU49_R": round(rng.uniform(5, 14), 1),
        "ECO1_R": round(rng.uniform(30, 80), 1),
        "ECO25_R": round(rng.uniform(0, 12), 1),
        "VIV82_R": round(rng.uniform(5, 95), 1),
    }
    for s in suprimidas:
        variables.pop(s, None)
    return {
        "_id": _id, "entidad": "11", "municipio": mun,
        "localidad": loc, "ageb": ageb,
        "centroide": {"type": "Point", "coordinates": [round(rng.uniform(-101.9, -100.6), 5),
                                                       round(rng.uniform(20.4, 21.3), 5)]},
        "variables": variables,
        "variables_suprimidas": suprimidas,
        "cobertura_escolar": {
            "primaria": {"radio_m": 1000, "n_en_radio": rng.randint(0, 4),
                         "mas_cercana": {"escuela_id": f"SINT{1 + i % 10:04d}",
                                         "dist_m": round(rng.uniform(50, 2500), 1)}},
            "secundaria": {"radio_m": 3000, "n_en_radio": rng.randint(0, 3),
                           "mixta": {"n_en_radio": rng.randint(0, 2),
                                     "dist_m": round(rng.uniform(100, 4000), 1)}}},
        "riesgo": {"indice": round(rng.random(), 3), "indice_min": 0.2, "indice_max": 0.6, "version": "v1",
                   "corrida_id": "sintetico_r1",
                   "componentes": {"exposicion": 0.5, "frecuencia": 0.4, "lejania": 0.7, "vulnerabilidad": 0.3}},
        "meta": {"fuente": "SINTETICO", "carga": CARGA},
    }


def _escuela(rng, i):
    clase = list(CLASES)[i % len(CLASES)]
    nivel, sost = CLASES[clase]
    mun = MUNICIPIOS[i % len(MUNICIPIOS)][0]
    return {
        "_id": f"SINT{i + 1:04d}", "nombre": f"ESCUELA SINTÉTICA {i + 1:02d}",
        "nombre_busqueda": f"escuela sintetica {i + 1:02d}",
        "scian": {"sector": "61", "rama": clase[:4], "clase": clase},
        "nivel": nivel, "sostenimiento": sost,
        "per_ocu": rng.choice(["0 a 5 personas", "6 a 10 personas", "11 a 30 personas"]),
        "ubicacion": {"type": "Point", "coordinates": [round(rng.uniform(-101.9, -100.6), 5),
                                                       round(rng.uniform(20.4, 21.3), 5)]},
        "municipio": mun, "meta": {"fuente": "SINTETICO", "corte": CORTE},
    }


def validos():
    """Documentos que el validador debe ACEPTAR: {colección: [docs]}."""
    rng = random.Random(SEMILLA)
    return {
        "manzanas": [_manzana(rng, i) for i in range(20)],
        "escuelas": [_escuela(rng, i) for i in range(10)],
        "municipios": [{"_id": c, "nombre": n, "entidad": "11",
                        "agregados": {"n_manzanas": 0}} for c, n in MUNICIPIOS],
    }


def invalidos():
    """Casos que el validador debe RECHAZAR: [(colección, etiqueta, documento)].
    Cada caso rompe una sola regla sobre un documento que, sin ese cambio, sería válido."""
    v = validos()
    m, e, u = v["manzanas"][0], v["escuelas"][0], v["municipios"][0]
    casos = []

    def caso(col, base, etiqueta, cambio):
        d = copy.deepcopy(base)
        cambio(d)
        casos.append((col, etiqueta, d))

    # --- manzanas ---
    caso("manzanas", m, "_id con 15 dígitos", lambda d: d.update(_id=d["_id"][:-1]))
    caso("manzanas", m, "_id con letra fuera de la posición del AGEB",
         lambda d: d.update(_id=d["_id"][:5] + "A" + d["_id"][6:]))
    caso("manzanas", m, "_id con 'a' minúscula en el AGEB",
         lambda d: d.update(_id=d["_id"][:12] + "a" + d["_id"][13:]))
    caso("manzanas", m, "_id de otra entidad (01)", lambda d: d.update(_id="01" + d["_id"][2:]))
    caso("manzanas", m, "municipio fuera de catálogo (099)", lambda d: d.update(municipio="099"))
    caso("manzanas", m, "sin centroide", lambda d: d.pop("centroide"))
    caso("manzanas", m, "centroide fuera de Guanajuato (lon -110)",
         lambda d: d["centroide"].update(coordinates=[-110.0, 21.0]))
    caso("manzanas", m, "coordenadas en orden [lat, lon]",
         lambda d: d["centroide"].update(coordinates=[21.12, -101.68]))
    caso("manzanas", m, "relativa mayor a 100 (EDU4_R = 140)",
         lambda d: d["variables"].update(EDU4_R=140.0))
    caso("manzanas", m, "código de supresión en variables (ECO1_R = -6)",
         lambda d: d["variables"].update(ECO1_R=-6))
    caso("manzanas", m, "nombre de variable en minúsculas",
         lambda d: d["variables"].update(edu4_r=10.0))
    caso("manzanas", m, "promedio de escolaridad imposible (EDU49_R = 75)",
         lambda d: d["variables"].update(EDU49_R=75.0))
    caso("manzanas", m, "valor de variable como texto",
         lambda d: d["variables"].update(POB1="120"))
    caso("manzanas", m, "nivel de cobertura inexistente (posgrado)",
         lambda d: d["cobertura_escolar"].update(posgrado={"radio_m": 1000, "n_en_radio": 1}))
    caso("manzanas", m, "distancia negativa",
         lambda d: d["cobertura_escolar"]["primaria"]["mas_cercana"].update(dist_m=-5.0))
    caso("manzanas", m, "mixta con conteo negativo",
         lambda d: d["cobertura_escolar"]["secundaria"].update(mixta={"n_en_radio": -1, "dist_m": 10.0}))
    caso("manzanas", m, "mixta sin distancia",
         lambda d: d["cobertura_escolar"]["secundaria"].update(mixta={"n_en_radio": 1}))
    caso("manzanas", m, "coordenadas como texto",
         lambda d: d["centroide"].update(coordinates=["-101.68", "21.12"]))
    caso("manzanas", m, "coordenadas con tres componentes",
         lambda d: d["centroide"].update(coordinates=[-101.68, 21.12, 1800.0]))
    caso("manzanas", m, "coordenadas con un solo número",
         lambda d: d["centroide"].update(coordinates=[-101.68]))
    caso("manzanas", m, "longitud fuera de intervalo global (190)",
         lambda d: d["centroide"].update(coordinates=[190.0, 21.12]))
    caso("manzanas", m, "latitud fuera de intervalo global (95)",
         lambda d: d["centroide"].update(coordinates=[-101.68, 95.0]))
    caso("manzanas", m, "componente de riesgo fuera de [0, 1]",
         lambda d: d["riesgo"]["componentes"].update(lejania=1.4))
    caso("manzanas", m, "componente de riesgo no declarado",
         lambda d: d["riesgo"]["componentes"].update(poblacion=0.5))
    caso("manzanas", m, "índice mínimo del riesgo negativo",
         lambda d: d["riesgo"].update(indice_min=-0.1))
    caso("manzanas", m, "índice de riesgo fuera de [0, 1]",
         lambda d: d["riesgo"].update(indice=1.7))
    caso("manzanas", m, "campo no declarado", lambda d: d.update(observaciones="x"))
    caso("manzanas", m, "variable suprimida con nombre inválido (elemento del arreglo)",
         lambda d: d.update(variables_suprimidas=["edu10"]))
    caso("manzanas", m, "variable suprimida repetida (elementos no únicos)",
         lambda d: d.update(variables_suprimidas=["EDU10", "EDU10"]))
    caso("manzanas", m, "fecha de carga como texto",
         lambda d: d["meta"].update(carga="2026-12-01"))
    caso("manzanas", m, "riesgo sin versión (campo obligatorio anidado)",
         lambda d: d["riesgo"].pop("version"))
    caso("manzanas", m, "escuela más cercana sin distancia",
         lambda d: d["cobertura_escolar"]["primaria"]["mas_cercana"].pop("dist_m"))
    # --- escuelas ---
    caso("escuelas", e, "clase de otro sector (722511)",
         lambda d: d["scian"].update(sector="61", rama="7225", clase="722511"))
    caso("escuelas", e, "nombre de búsqueda con acento y mayúsculas",
         lambda d: d.update(nombre_busqueda="ESCUELA SINTÉTICA 01"))
    caso("escuelas", e, "nombre de búsqueda con signos",
         lambda d: d.update(nombre_busqueda="escuela sintetica no. 01"))
    caso("escuelas", e, "nivel inexistente (kinder)", lambda d: d.update(nivel="kinder"))
    caso("escuelas", e, "sostenimiento inexistente (federal)",
         lambda d: d.update(sostenimiento="federal"))
    caso("escuelas", e, "campo de contacto del DENUE (telefono)",
         lambda d: d.update(telefono="4770000000"))
    caso("escuelas", e, "ubicación que no es un punto",
         lambda d: d["ubicacion"].update(type="LineString"))
    caso("escuelas", e, "estrato de personal fuera de catálogo",
         lambda d: d.update(per_ocu="muchas personas"))
    # --- municipios ---
    caso("municipios", u, "clave de municipio de 2 dígitos", lambda d: d.update(_id="47"))
    caso("municipios", u, "sin nombre", lambda d: d.pop("nombre"))
    return casos
