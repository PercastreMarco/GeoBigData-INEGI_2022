#!/usr/bin/env python3
"""Carga de Guanajuato a la base `proyecto_gto`: colecciones manzanas, escuelas y municipios.

Lee los Parquet de data/raw (SCINCE 2020 y DENUE 05/2022), transforma según el modelo de
PROYECTO/01_problema_y_modelo.md, valida con los $jsonSchema de PROYECTO/esquema/validadores.py y
carga con insert_many. Repetible desde un estado conocido: las colecciones se vacían al cargar.

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/scripts/01_cargar_datos.py --simular                    # sin tocar MongoDB
    python PROYECTO/scripts/01_cargar_datos.py --municipio 020 --reiniciar  # muestra: León
    python PROYECTO/scripts/01_cargar_datos.py --reiniciar                  # estado completo

Criterios de exclusión (todos se cuentan y se reportan, nada se descarta en silencio):
- manzanas sin población (POB1 = 0 o sin dato): sin exposición, y casi todas sus variables están suprimidas;
- escuelas sin nombre, sin coordenadas, o con clase SCIAN sin sostenimiento reconocible (p. ej. 611710);
- lo que rechace el validador: se registra id, regla y propiedad en datos/rechazados_<colección>.csv.
Las geometrías MultiPolygon se decodifican solo si el registro cuadra exactamente; si no, se reportan.
El DENUE se lee solo en las columnas del modelo: teléfono, correo, web y razón social nunca se cargan.
"""
import argparse
import csv
import os
import struct
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[1]          # PROYECTO/
REPO = RAIZ.parent
sys.path.insert(0, str(RAIZ / "esquema"))
sys.path.insert(0, str(REPO / "scripts"))

from comun import cargar_con_base  # noqa: E402
from validadores import VALIDADORES, aplicar, LON, LAT  # noqa: E402
from normalizar import normalizar_nombre  # noqa: E402

# clase SCIAN -> nivel. El último dígito de la clase da el sostenimiento (1 privado, 2 público).
NIVELES = {
    "611111": "preescolar", "611112": "preescolar",
    "611121": "primaria", "611122": "primaria",
    "611131": "secundaria", "611132": "secundaria", "611141": "secundaria", "611142": "secundaria",
    "611151": "media_superior", "611152": "media_superior",
    "611161": "media_superior", "611162": "media_superior",
    "611171": "mixta", "611172": "mixta",
    "611181": "especial", "611182": "especial",
    "611211": "superior", "611212": "superior", "611311": "superior", "611312": "superior",
}
# último dígito de la clase -> sostenimiento (611698 y 611699, "otros servicios educativos", usan 8 y 9)
SOSTENIMIENTO = {"1": "privado", "2": "publico", "8": "privado", "9": "publico"}
ESTRATOS = {"0 a 5 personas", "6 a 10 personas", "11 a 30 personas", "31 a 50 personas",
            "51 a 100 personas", "101 a 250 personas", "251 y más personas"}
BYTES_ESTIMADOS = {"manzanas": 1200, "escuelas": 450}


# ---------------------------------------------------------------- geometría Sedona
def _leer_anillos(b: bytes, pos: int):
    """[int anillos]{[int puntos][puntos × 2 doubles]} desde `pos`. Devuelve (anillos, nueva_pos)."""
    n_anillos = struct.unpack_from("<i", b, pos)[0]
    pos += 4
    if not 0 < n_anillos < 100000:
        raise ValueError("número de anillos absurdo")
    anillos = []
    for _ in range(n_anillos):
        n = struct.unpack_from("<i", b, pos)[0]
        pos += 4
        if not 0 <= n < 10_000_000:
            raise ValueError("número de puntos absurdo")
        anillos.append(np.frombuffer(b, dtype="<f8", count=2 * n, offset=pos).reshape(-1, 2))
        pos += 16 * n
    return anillos, pos


def decodificar_geometria(b: bytes):
    """Decodifica la geometría serializada por Sedona (little-endian).
    Polígono (tipo 3): [1 byte marca][int tipo][anillos].
    MultiPolygon (tipo 6): [marca][int tipo][int polígonos] y cada polígono en una de tres formas posibles
    (solo anillos; con int de tipo; con marca e int de tipo). Se acepta la primera forma que consuma
    EXACTAMENTE la longitud del registro; si ninguna cuadra se reporta como error, nunca se adivina.
    Devuelve (lista de polígonos, cada uno lista de anillos; error)."""
    if len(b) < 9:
        return None, "demasiado corta"
    tipo = struct.unpack_from("<i", b, 1)[0]
    try:
        if tipo == 3:
            anillos, pos = _leer_anillos(b, 5)
            return ([anillos], None) if pos == len(b) else (None, "tipo 3: longitud no cuadra")
        if tipo == 6:
            for variante in (1, 2, 3):
                try:
                    n = struct.unpack_from("<i", b, 5)[0]
                    if not 0 < n < 100000:
                        continue
                    pos, polis = 9, []
                    for _ in range(n):
                        if variante == 2:
                            if b[pos] != 1:
                                raise ValueError("sin marca")
                            pos += 1
                        if variante in (2, 3):
                            if struct.unpack_from("<i", b, pos)[0] != 3:
                                raise ValueError("sin tipo 3")
                            pos += 4
                        anillos, pos = _leer_anillos(b, pos)
                        polis.append(anillos)
                    if pos == len(b):
                        return polis, None
                except (struct.error, ValueError):
                    continue
            return None, "tipo 6 sin forma conocida"
    except (struct.error, ValueError) as e:
        return None, f"tipo {tipo}: {e}"
    return None, f"tipo {tipo}"


def centroides(col_geom, indices, muestras_error=None):
    """Centroide (x, y) en el CRS de origen de cada geometría de `indices`.
    Devuelve (xs, ys, errores); xs e ys alinean con `indices` (NaN si falló)."""
    from shapely.geometry import MultiPolygon, Polygon
    arr = col_geom.combine_chunks()
    plano = arr.values.to_numpy(zero_copy_only=False)
    offs = arr.offsets.to_numpy()
    xs = np.full(len(indices), np.nan)
    ys = np.full(len(indices), np.nan)
    errores = Counter()
    for k, i in enumerate(indices):
        b = plano[offs[i]:offs[i + 1]].astype(np.int8).tobytes()
        polis, err = decodificar_geometria(b)
        if err:
            errores[err] += 1
            if muestras_error is not None and len(muestras_error) < 3:
                muestras_error.append((err, len(b), list(struct.unpack_from("<12i", b, 0))
                                       if len(b) >= 48 else list(b[:48])))
            continue
        try:
            ps = [Polygon(r[0], r[1:]) for r in polis]
            g = ps[0] if len(ps) == 1 else MultiPolygon(ps)
            c = g.centroid
            xs[k], ys[k] = c.x, c.y
        except Exception:
            errores["polígono inválido"] += 1
    return xs, ys, errores


# ---------------------------------------------------------------- transformación
def construir_manzanas(cfg, a, resumen):
    raw = Path(cfg["datos"]["directorio_raw"]) / cfg["datos"]["scince"]["directorio"] / f'{cfg["estado"]}.parquet'
    esquema = pq.read_schema(raw if raw.is_file() else next(raw.glob("*.parquet")))
    presentes = [v for v in cfg["variables"] if v in esquema.names]
    faltan = [v for v in cfg["variables"] if v not in esquema.names]
    t = pq.read_table(raw, columns=["CVEGEO", "geometry"] + presentes)
    df = t.select([c for c in t.column_names if c != "geometry"]).to_pandas()
    resumen["manzanas_leidas"] = len(df)
    resumen["variables_faltantes"] = faltan

    df["municipio"] = df["CVEGEO"].str[2:5]
    if a.municipio:
        df = df[df["municipio"] == a.municipio]
    resumen["manzanas_en_alcance"] = len(df)
    sin_pob = ~(df["POB1"] > 0)
    resumen["excluidas_sin_poblacion"] = int(sin_pob.sum())
    if not a.incluir_sin_poblacion:
        df = df[~sin_pob]

    idx = df.index.to_numpy()
    muestras = []
    xs, ys, errores = centroides(t.column("geometry"), idx, muestras)
    resumen["geometrias_con_error"] = dict(errores)
    if muestras:
        resumen["muestras_de_geometria_con_error (motivo, bytes, primeros 12 enteros)"] = muestras
    from pyproj import Transformer
    tr = Transformer.from_crs(cfg.get("crs_origen", "EPSG:6372"), cfg.get("crs_destino", "EPSG:4326"),
                              always_xy=True)
    lon, lat = tr.transform(xs, ys)
    df = df.assign(lon_c=lon, lat_c=lat)
    ok = np.isfinite(df["lon_c"]) & np.isfinite(df["lat_c"])
    resumen["excluidas_sin_centroide"] = int((~ok).sum())
    df = df[ok]
    resumen["centroide_lon"] = (float(df["lon_c"].min()), float(df["lon_c"].max()))
    resumen["centroide_lat"] = (float(df["lat_c"].min()), float(df["lat_c"].max()))
    resumen["centroides_en_rectangulo"] = int(((df["lon_c"].between(*LON)) & (df["lat_c"].between(*LAT))).sum())

    ahora = datetime.now()
    recortes = 0
    docs = []
    for fila in df.itertuples(index=False):
        d = fila._asdict()
        cve = d["CVEGEO"]
        variables, suprimidas = {}, []
        for v in presentes:
            val = d[v]
            if val is None or (isinstance(val, float) and np.isnan(val)):
                continue
            if val < 0:
                suprimidas.append(v)
                continue
            if v.endswith("_R"):
                val = float(val)
                if 100 < val <= 100.01 and not v.startswith(("EDU49", "EDU50", "EDU51")):
                    val, recortes = 100.0, recortes + 1
            else:
                val = int(val) if float(val).is_integer() else float(val)
            variables[v] = val
        docs.append({
            "_id": cve, "entidad": cve[:2], "municipio": cve[2:5], "localidad": cve[5:9],
            "ageb": cve[9:13],
            "centroide": {"type": "Point", "coordinates": [float(d["lon_c"]), float(d["lat_c"])]},
            "variables": variables, "variables_suprimidas": sorted(suprimidas),
            "meta": {"fuente": "SCINCE 2020", "carga": ahora},
        })
    resumen["valores_relativos_recortados_a_100"] = recortes
    return docs


def construir_escuelas_y_municipios(cfg, a, resumen):
    raw = Path(cfg["datos"]["directorio_raw"]) / cfg["datos"]["denue"]["directorio"] / f'{cfg["entidad_clave"]}.parquet'
    cols = ["id", "nom_estab", "codigo_act", "per_ocu", "cve_mun", "municipio", "latitud", "longitud"]
    df = pq.read_table(raw, columns=cols).to_pandas()
    resumen["denue_leidos"] = len(df)
    df["cve_mun"] = df["cve_mun"].astype(str).str.extract(r"(\d+)")[0].str.zfill(3)
    catalogo = (df[["cve_mun", "municipio"]].dropna().drop_duplicates("cve_mun")
                .sort_values("cve_mun"))
    df["clase"] = df["codigo_act"].astype(str)
    df = df[df["clase"].str.startswith("61")]
    resumen["sector_61"] = len(df)
    if a.municipio:
        df = df[df["cve_mun"] == a.municipio]
    resumen["escuelas_en_alcance"] = len(df)

    df["lat"] = pd.to_numeric(df["latitud"], errors="coerce")
    df["lon"] = pd.to_numeric(df["longitud"], errors="coerce")
    sin_nombre = df["nom_estab"].fillna("").astype(str).str.strip() == ""
    sin_coord = df["lat"].isna() | df["lon"].isna()
    sin_sost = ~df["clase"].str[-1].isin(list(SOSTENIMIENTO))
    resumen["escuelas_excluidas"] = {
        "sin nombre": int(sin_nombre.sum()), "sin coordenadas": int(sin_coord.sum()),
        "clase sin sostenimiento (último dígito fuera de 1, 2, 8, 9)": int(sin_sost.sum())}
    df = df[~(sin_nombre | sin_coord | sin_sost)]

    ahora_corte = datetime(2022, 5, 1)
    sin_estrato, docs = 0, []
    for f in df.itertuples(index=False):
        c = f.clase
        _id = int(f.id) if isinstance(f.id, float) and float(f.id).is_integer() else f.id
        nombre = str(f.nom_estab).strip()
        d = {"_id": str(_id), "nombre": nombre, "nombre_busqueda": normalizar_nombre(nombre),
             "scian": {"sector": c[:2], "rama": c[:4], "clase": c},
             "nivel": NIVELES.get(c, "otro"),
             "sostenimiento": SOSTENIMIENTO[c[-1]],
             "ubicacion": {"type": "Point", "coordinates": [float(f.lon), float(f.lat)]},
             "municipio": f.cve_mun, "meta": {"fuente": "DENUE 05/2022", "corte": ahora_corte}}
        if f.per_ocu in ESTRATOS:
            d["per_ocu"] = f.per_ocu
        else:
            sin_estrato += 1
        docs.append(d)
    resumen["escuelas_sin_estrato_valido"] = sin_estrato
    resumen["escuelas_por_nivel"] = dict(Counter(d["nivel"] for d in docs))
    resumen["escuelas_lon"] = (min(d["ubicacion"]["coordinates"][0] for d in docs),
                               max(d["ubicacion"]["coordinates"][0] for d in docs))
    resumen["escuelas_lat"] = (min(d["ubicacion"]["coordinates"][1] for d in docs),
                               max(d["ubicacion"]["coordinates"][1] for d in docs))
    return docs, catalogo


def construir_municipios(catalogo, manzanas, escuelas, a):
    pob = Counter()
    nman = Counter()
    for m in manzanas:
        nman[m["municipio"]] += 1
        pob[m["municipio"]] += m["variables"].get("POB1", 0)
    nesc = Counter(e["municipio"] for e in escuelas)
    docs = []
    for f in catalogo.itertuples(index=False):
        d = {"_id": f.cve_mun, "nombre": str(f.municipio).strip(), "entidad": "11"}
        if not a.municipio or f.cve_mun == a.municipio:
            d["agregados"] = {"n_manzanas": nman[f.cve_mun], "poblacion": int(pob[f.cve_mun]),
                              "n_escuelas": nesc[f.cve_mun]}
        docs.append(d)
    return docs


# ---------------------------------------------------------------- carga
def motivo(err) -> str:
    try:
        reglas = err["errInfo"]["details"]["schemaRulesNotSatisfied"]
        partes = []
        for r in reglas:
            props = [p.get("propertyName", "") for p in r.get("propertiesNotSatisfied", [])]
            partes.append((r.get("operatorName", "") + (f" ({', '.join(props)})" if props else "")))
        return "; ".join(partes)
    except Exception:
        return (err.get("errmsg") or "")[:120]


def cargar(db, nombre, docs, lote=2000):
    from pymongo.errors import BulkWriteError
    insertados, rechazos = 0, []
    for i in range(0, len(docs), lote):
        parte = docs[i:i + lote]
        try:
            insertados += len(db[nombre].insert_many(parte, ordered=False).inserted_ids)
        except BulkWriteError as e:
            insertados += e.details["nInserted"]
            for w in e.details["writeErrors"]:
                rechazos.append((parte[w["index"]]["_id"], motivo(w)))
    return insertados, rechazos


def guardar_rechazos(nombre, rechazos, carpeta):
    ruta = carpeta / f"rechazados_{nombre}.csv"
    if rechazos:
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["_id", "regla_incumplida", "criterio"])
            for _id, por in rechazos:
                w.writerow([_id, por, "excluido de la carga; revisar el dato de origen"])
    elif ruta.exists():
        ruta.unlink()
    return ruta


def tamano_total_mb(client):
    try:
        return sum(d.get("sizeOnDisk", 0) for d in client.list_databases()) / 1e6
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="PROYECTO/config.yaml")
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--municipio", help="clave de 3 dígitos: carga solo esa muestra (p. ej. 020 = León)")
    ap.add_argument("--simular", action="store_true", help="transforma y reporta sin tocar MongoDB")
    ap.add_argument("--reiniciar", action="store_true", help="vacía las colecciones antes de cargar")
    ap.add_argument("--incluir-sin-poblacion", action="store_true")
    ap.add_argument("--forzar", action="store_true", help="omite la advertencia de cupo del M0")
    ap.add_argument("--reporte", default="PROYECTO/datos/reporte_carga.md")
    a = ap.parse_args()

    cfg = cargar_con_base(a.config)
    resumen = {}
    manzanas = construir_manzanas(cfg, a, resumen)
    escuelas, catalogo = construir_escuelas_y_municipios(cfg, a, resumen)
    municipios = construir_municipios(catalogo, manzanas, escuelas, a)
    resumen["manzanas_a_cargar"] = len(manzanas)
    resumen["escuelas_a_cargar"] = len(escuelas)
    resumen["municipios_a_cargar"] = len(municipios)

    L = [f"# Reporte de carga ({'simulación' if a.simular else 'carga real'}, "
         f"{datetime.now():%Y-%m-%d %H:%M})\n",
         f"Base `{a.db}`; alcance: {'municipio ' + a.municipio if a.municipio else 'estado completo'}.\n",
         "## Transformación\n"]
    for k, v in resumen.items():
        L.append(f"- {k}: {v}")
    est = (len(manzanas) * BYTES_ESTIMADOS["manzanas"] + len(escuelas) * BYTES_ESTIMADOS["escuelas"]) / 1e6
    L.append(f"- tamaño estimado sin índices: {est:.0f} MB (supuesto de 1200 B por manzana y 450 B por escuela)")

    if not a.simular:
        from dotenv import load_dotenv
        from pymongo import MongoClient
        load_dotenv(".env")
        client = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)
        db = client[a.db]
        usado = tamano_total_mb(client)
        L.append(f"- espacio en disco usado hoy por todas las bases del clúster: "
                 f"{'n/d' if usado is None else f'{usado:.0f} MB'} de 512 MB")
        if usado is not None and usado + est * 1.5 > 480 and not a.forzar:
            print("\n".join(L))
            sys.exit(f"ABORTADO: {usado:.0f} MB usados + ~{est * 1.5:.0f} MB por cargar se acerca al cupo "
                     "del M0 (512 MB). Libera espacio o usa --forzar.")
        existentes = [n for n in VALIDADORES if n in db.list_collection_names()
                      and db[n].estimated_document_count() > 0]
        if existentes and not a.reiniciar:
            sys.exit(f"Las colecciones {existentes} ya tienen datos. Usa --reiniciar para vaciarlas.")
        for n in VALIDADORES:
            db.drop_collection(n)
        aplicar(db)
        L.append("\n## Carga\n")
        carpeta = RAIZ / "datos"
        for nombre, docs in (("manzanas", manzanas), ("escuelas", escuelas), ("municipios", municipios)):
            ins, rech = cargar(db, nombre, docs)
            ruta = guardar_rechazos(nombre, rech, carpeta)
            por = Counter(r for _, r in rech)
            L.append(f"- {nombre}: {ins:,} insertados de {len(docs):,}; {len(rech):,} rechazados por el validador"
                     + (f" (detalle en {ruta.relative_to(REPO)})" if rech else ""))
            for regla, n in por.most_common(5):
                L.append(f"    - {regla}: {n:,}")
        L.append("\n## Tamaño real en MongoDB\n")
        L.append("| Colección | Documentos | Tamaño medio (B) | Datos (MB) | Almacenamiento (MB) |")
        L.append("|---|---|---|---|---|")
        for nombre in VALIDADORES:
            s = db.command("collStats", nombre)
            L.append(f"| {nombre} | {s['count']:,} | {s.get('avgObjSize', 0):,.0f} | "
                     f"{s['size'] / 1e6:.1f} | {s['storageSize'] / 1e6:.1f} |")
        Path(a.reporte).parent.mkdir(parents=True, exist_ok=True)
        Path(a.reporte).write_text("\n".join(L) + "\n", encoding="utf-8")
        L.append(f"\nGuardado en {a.reporte}")
    print("\n".join(L))


if __name__ == "__main__":
    main()
