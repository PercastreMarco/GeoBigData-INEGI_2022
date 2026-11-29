"""Genera docs/CATALOGO_VARIABLES.md: variables disponibles en SCINCE 2020 y DENUE.

Lee los Parquet locales con pyarrow (sin Spark; la columna de geometría no se carga) y
calcula, para cada variable, tipo, rango observado y porcentaje de valores presentes.
Las descripciones salen de config/descripciones_variables.yaml; las que no estén ahí se
marcan 'pendiente' (no se inventan).

Uso (raíz del repo, .venv activo):
    python scripts/07_catalogo_variables.py
    python scripts/07_catalogo_variables.py --config casos/fase1_aguascalientes/config.yaml --salida docs/CATALOGO_VARIABLES.md
"""
import argparse
import re
from datetime import date
from pathlib import Path

from comun import cargar_con_base
import yaml


def _promedios():
    """Variables `_R` que son promedios (no porcentajes): marcadas con "(promedio" en el YAML."""
    ruta = Path("config/descripciones_variables.yaml")
    if not ruta.exists():
        return set()
    d = (yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}).get("scince", {})
    return {k for k, v in d.items() if "(promedio" in str(v.get("descripcion", ""))}


_PROMEDIOS = _promedios()

# Prefijo de columna -> tema del SCINCE 2020. INFERIDO por el nombre del prefijo y los 13 temas
# publicados por INEGI (Población, Vivienda, Fecundidad, Mortalidad, Migración, Etnicidad,
# Discapacidad, Educación, Características económicas, Servicios de salud, Situación conyugal,
# Hogares censales, Religión); confirmar con el diccionario oficial.
TEMAS = {
    "POB": "Población (incluye grupos de edad, sexo y otros indicadores demográficos)",
    "VIV": "Vivienda", "ECO": "Características económicas", "EDU": "Educación",
    "DISC": "Discapacidad", "MIG": "Migración", "HOGAR": "Hogares censales",
    "SALUD": "Servicios de salud", "INDI": "Etnicidad (población indígena)",
    "AFRO": "Etnicidad (población afrodescendiente)", "RELIG": "Religión",
    "SCONY": "Situación conyugal", "FEC": "Fecundidad", "MOR": "Mortalidad",
}
NO_VARIABLES = {"CVEGEO", "OID", "geometry"}

# Campos del DENUE: descripción según la nomenclatura del DENUE (no extraída de un documento
# oficial en la generación de este catálogo; confirmar con el descriptor de INEGI).
DENUE_CAMPOS = {
    "id": "Identificador numérico del registro",
    "clee": "Clave del establecimiento (CLEE), única por unidad económica",
    "nom_estab": "Nombre comercial del establecimiento",
    "raz_social": "Razón social",
    "codigo_act": "Código de la clase de actividad económica (SCIAN, 6 dígitos)",
    "nombre_act": "Nombre de la clase de actividad económica",
    "per_ocu": "Estrato de personal ocupado",
    "tipo_vial": "Tipo de vialidad", "nom_vial": "Nombre de la vialidad",
    "tipo_v_e_1": "Tipo de la 1.ª vialidad de referencia (entre calles)",
    "nom_v_e_1": "Nombre de la 1.ª vialidad de referencia",
    "tipo_v_e_2": "Tipo de la 2.ª vialidad de referencia",
    "nom_v_e_2": "Nombre de la 2.ª vialidad de referencia",
    "tipo_v_e_3": "Tipo de la vialidad posterior",
    "nom_v_e_3": "Nombre de la vialidad posterior",
    "numero_ext": "Número exterior", "letra_ext": "Letra o parte alfanumérica del número exterior",
    "edificio": "Edificio", "edificio_e": "Piso o nivel del edificio",
    "numero_int": "Número interior", "letra_int": "Letra o parte alfanumérica del número interior",
    "tipo_asent": "Tipo de asentamiento humano", "nomb_asent": "Nombre del asentamiento humano",
    "tipoCenCom": "Tipo de centro comercial", "nom_CenCom": "Nombre del centro comercial",
    "num_local": "Número de local", "cod_postal": "Código postal",
    "cve_ent": "Clave de entidad", "entidad": "Nombre de la entidad",
    "cve_mun": "Clave de municipio", "municipio": "Nombre del municipio",
    "cve_loc": "Clave de localidad", "localidad": "Nombre de la localidad",
    "ageb": "Clave del AGEB", "manzana": "Clave de la manzana",
    "telefono": "Teléfono", "correoelec": "Correo electrónico", "www": "Sitio de Internet",
    "tipoUniEco": "Tipo de unidad económica (fija o semifija)",
    "latitud": "Latitud (grados, WGS84)", "longitud": "Longitud (grados, WGS84)",
    "fecha_alta": "Fecha de incorporación al DENUE",
    "geometry": "Geometría del punto (serialización de Sedona; ver docs/ESQUEMA_MONGODB.md)",
}
SECTORES = {
    "11": "Agricultura, cría y explotación de animales, aprovechamiento forestal, pesca y caza",
    "21": "Minería", "22": "Energía eléctrica, agua y gas", "23": "Construcción",
    "31": "Industrias manufactureras", "32": "Industrias manufactureras",
    "33": "Industrias manufactureras", "43": "Comercio al por mayor",
    "46": "Comercio al por menor", "48": "Transportes, correos y almacenamiento",
    "49": "Transportes, correos y almacenamiento", "51": "Información en medios masivos",
    "52": "Servicios financieros y de seguros",
    "53": "Servicios inmobiliarios y de alquiler de bienes muebles e intangibles",
    "54": "Servicios profesionales, científicos y técnicos", "55": "Corporativos",
    "56": "Servicios de apoyo a los negocios y manejo de residuos",
    "61": "Servicios educativos", "62": "Servicios de salud y de asistencia social",
    "71": "Servicios de esparcimiento culturales y deportivos, y otros servicios recreativos",
    "72": "Servicios de alojamiento temporal y de preparación de alimentos y bebidas",
    "81": "Otros servicios excepto actividades gubernamentales",
    "93": "Actividades legislativas, gubernamentales y de impartición de justicia",
}


def md(texto):
    return str(texto).replace("|", "\\|").replace("\n", " ")


def fmt(x):
    return "—" if x is None or x != x else (f"{x:,.1f}" if abs(x) < 1e6 else f"{x:,.0f}")


def catalogo_scince(cfg, desc, usadas):
    import pyarrow.dataset as ds
    ruta = Path(cfg["datos"]["directorio_raw"]) / cfg["datos"]["scince"]["directorio"] / f'{cfg["estado"]}.parquet'
    d = ds.dataset(str(ruta), format="parquet")
    cols = [c for c in d.schema.names if c not in NO_VARIABLES]
    df = d.to_table(columns=cols).to_pandas()
    n = len(df)
    fam = {}
    for c in cols:
        pref = re.match(r"[A-Za-z]+", c).group()
        fam.setdefault(pref, []).append(c)
    sal = [f"## 1. SCINCE 2020 ({cfg['estado']})\n",
           f"Fuente: `{ruta}`. **{n:,} manzanas** y **{len(cols)} variables numéricas** "
           "(más `CVEGEO`, `OID` y la geometría).\n",
           "Convención: un código terminado en `_R` es el indicador **relativo** (porcentaje); "
           "el mismo código sin `_R` es el **absoluto** (conteo). Los porcentajes se verifican "
           "con el rango observado de los valores válidos (máximo ≤ 100).\n",
           "**Valores negativos.** En estos archivos los datos suprimidos o no aplicables no vienen "
           "como nulos sino como **números negativos** (p. ej. -8). Aquí `Válida` es el % de "
           "manzanas con valor >= 0, `Negativa` el % con código negativo, y mín/media/máx se "
           "calculan solo con valores válidos. El análisis actual trata nulos y negativos como 0 "
           "(celda 26 del notebook), así que esas manzanas entran al KMeans con 0. El significado "
           "de cada código negativo está pendiente de confirmar con la fuente oficial (ver 1.3).\n",
           "### 1.1 Resumen por prefijo\n",
           "| Prefijo | Tema (inferido) | Variables | Absolutas | Relativas (_R) | Solo relativa |",
           "|---|---|---:|---:|---:|---:|"]
    for pref, lst in sorted(fam.items(), key=lambda kv: -len(kv[1])):
        rel = [c for c in lst if c.endswith("_R")]
        ab = [c for c in lst if not c.endswith("_R")]
        solo_rel = [c for c in rel if c[:-2] not in lst]
        sal.append(f"| `{pref}` | {TEMAS.get(pref, 'sin clasificar')} | {len(lst)} | {len(ab)} | "
                   f"{len(rel)} | {len(solo_rel)} |")
    sal += ["", "### 1.2 Todas las variables\n",
            "`Válida` = % de manzanas con valor >= 0; `Negativa` = % con código negativo (suprimido). `Usada` marca las variables que usa "
            "el análisis actual (`casos/fase1_aguascalientes/config.yaml`). Descripción `pendiente` = aún sin "
            "verificar con la fuente oficial.\n",
            "| Código | Tipo | Descripción | Válida | Negativa | Mín | Media | Máx | Usada |",
            "|---|---|---|---:|---:|---:|---:|---:|:---:|"]
    pendientes = 0
    orden = sorted(cols, key=lambda c: (re.match(r"[A-Za-z]+", c).group(),
                                        int(re.search(r"\d+", c).group()) if re.search(r"\d+", c) else 0,
                                        c.endswith("_R")))
    for c in orden:
        s = df[c]
        val = s[s >= 0]
        tipo = "absoluto"
        if c.endswith("_R"):
            tipo = "relativo (%)" if (len(val) == 0 or val.max() <= 100.0001) else "relativo, NO es % (máx > 100)"
            if c in _PROMEDIOS:
                tipo = "promedio (años; NO es %)"
        info = desc.get(c)
        texto = md(info["descripcion"]) if info else "pendiente"
        pendientes += 0 if info else 1
        sal.append(f"| `{c}` | {tipo} | {texto} | {100 * len(val) / n:.1f}% | "
                   f"{100 * (s < 0).sum() / n:.1f}% | {fmt(val.min()) if len(val) else '—'} | "
                   f"{fmt(val.mean()) if len(val) else '—'} | {fmt(val.max()) if len(val) else '—'} | "
                   f"{'sí' if c in usadas else ''} |")
    rel_fuera = [c for c in cols if c.endswith("_R") and (df[c][df[c] >= 0].max() > 100.0001)]
    neg = df[cols].stack()
    neg = neg[neg < 0].value_counts().sort_index()
    sal += ["", "### 1.3 Códigos negativos presentes\n",
            "Valores negativos distintos encontrados en todas las variables y cuántas veces aparecen "
            "(celdas manzana x variable). Su significado debe confirmarse con la fuente oficial.\n",
            "| Valor | Apariciones |", "|---:|---:|"]
    for k, v in neg.items():
        sal.append(f"| {k:g} | {v:,} |")
    if neg.empty:
        sal.append("| (ninguno) | 0 |")
    if rel_fuera:
        sal += ["", "Las variables `_R` con máximo > 100 no son porcentajes. El tema Población de SCINCE "
                "incluye 'medidas' (relación hombres-mujeres, razón de dependencia, edad mediana e "
                "índice de envejecimiento), que pueden pasar de 100; confirmar cuál es cuál con la "
                "fuente oficial."]
    sal += ["", f"Verificación: relativas con máximo > 100: {len(rel_fuera)}"
            + (f" ({', '.join(rel_fuera[:10])})" if rel_fuera else "") + f". "
            f"Variables con descripción pendiente: {pendientes} de {len(cols)}.\n"]
    return sal


def catalogo_denue(cfg):
    import pyarrow.dataset as ds
    ruta = Path(cfg["datos"]["directorio_raw"]) / cfg["datos"]["denue"]["directorio"] / f'{cfg["entidad_clave"]}.parquet'
    d = ds.dataset(str(ruta), format="parquet")
    cols = [c for c in d.schema.names if c != "geometry"]
    df = d.to_table(columns=cols).to_pandas()
    n = len(df)
    tipos = {f.name: str(f.type) for f in d.schema}
    sal = [f"## 2. DENUE ({cfg['entidad_clave']}, edición 05/2022)\n",
           f"Fuente: `{ruta}`. **{n:,} establecimientos** y **{len(d.schema.names)} columnas**.\n",
           "### 2.1 Campos\n",
           "Las descripciones siguen la nomenclatura del DENUE y deben confirmarse con el "
           "descriptor de INEGI. `Presente` = % de registros con valor no vacío.\n",
           "| Campo | Tipo | Descripción | Presente | Ejemplo |", "|---|---|---|---:|---|"]
    for c in d.schema.names:
        if c == "geometry":
            sal.append(f"| `geometry` | {md(tipos[c])} | {DENUE_CAMPOS[c]} | 100.0% | — |")
            continue
        s = df[c]
        vac = s.notna() & (s.astype(str).str.strip() != "")
        ej = s[vac].iloc[0] if vac.any() else ""
        sal.append(f"| `{c}` | {tipos[c]} | {md(DENUE_CAMPOS.get(c, 'pendiente'))} | "
                   f"{100 * vac.mean():.1f}% | {md(str(ej)[:40])} |")
    sal += ["", "### 2.2 Jerarquía del SCIAN en `codigo_act`\n",
            "`codigo_act` tiene 6 dígitos (clase): sector = 2 primeros, subsector = 3, rama = 4, "
            "subrama = 5, clase = 6. En Atlas se guardan como `actividad.sector`, `actividad.rama` "
            "y `actividad.clase`.\n", "### 2.3 Establecimientos por sector\n",
            "| Sector | Nombre | Establecimientos |", "|---|---|---:|"]
    sec = df["codigo_act"].astype(str).str[:2]
    for k, v in sec.value_counts().items():
        sal.append(f"| {k} | {md(SECTORES.get(k, 'sin nombre en el catálogo'))} | {v:,} |")
    sal += ["", "### 2.4 Las 40 clases de actividad más frecuentes\n",
            "| `codigo_act` | `nombre_act` | Establecimientos |", "|---|---|---:|"]
    top = df.groupby(["codigo_act", "nombre_act"]).size().sort_values(ascending=False).head(40)
    for (cod, nom), v in top.items():
        sal.append(f"| {cod} | {md(nom)} | {v:,} |")
    for campo, titulo in (("per_ocu", "2.5 Estratos de personal ocupado (`per_ocu`)"),
                          ("tipoUniEco", "2.6 Tipo de unidad económica (`tipoUniEco`)")):
        sal += ["", f"### {titulo}\n", "| Valor | Establecimientos |", "|---|---:|"]
        for k, v in df[campo].value_counts(dropna=False).items():
            sal.append(f"| {md(k)} | {v:,} |")
    interes = [str(c) for c in cfg["codigo_actividad_interes"]]
    sal += ["", "### 2.7 Actividad de interés del análisis actual\n"]
    for c in interes:
        sub = df[df["codigo_act"].astype(str) == c]
        sal.append(f"- `{c}`: {sub['nombre_act'].iloc[0] if len(sub) else 'sin registros'} "
                   f"({len(sub):,} establecimientos)")
    sal.append("")
    return sal


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--descripciones", default="config/descripciones_variables.yaml")
    ap.add_argument("--salida", default="docs/CATALOGO_VARIABLES.md")
    a = ap.parse_args()
    cfg = cargar_con_base(a.config)
    desc = {}
    if Path(a.descripciones).exists():
        desc = (yaml.safe_load(open(a.descripciones, encoding="utf-8")) or {}).get("scince", {})
    texto = ["# Catálogo de variables disponibles (SCINCE 2020 y DENUE)\n",
             f"Generado el {date.today():%d/%m/%Y} con `scripts/07_catalogo_variables.py` a partir de los "
             "Parquet de INEGI en `data/raw/`. Las descripciones verificadas viven en "
             "`config/descripciones_variables.yaml`; se amplían ahí y se vuelve a generar este archivo.\n",
             "Este catálogo describe lo que **hay** en los archivos (Aguascalientes). Para elegir variables "
             "de un análisis, ver `casos/fase1_aguascalientes/config.yaml` (`variables`).\n"]
    texto += catalogo_scince(cfg, desc, set(cfg["variables"]))
    texto += catalogo_denue(cfg)
    Path(a.salida).write_text("\n".join(texto), encoding="utf-8")
    print(f"Escrito {a.salida} ({Path(a.salida).stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
