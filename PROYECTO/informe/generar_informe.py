"""Maqueta el informe final en PDF (reportlab) con las figuras de PROYECTO/informe/figuras.

Uso:  python PROYECTO/informe/generar_figuras.py && python PROYECTO/informe/generar_informe.py
El texto y las cifras están redactados a mano a partir de los JSON de PROYECTO/analisis;
si se repiten los análisis con otros datos o semillas, hay que revisarlos (ver README.md).
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, KeepTogether, NextPageTemplate)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import matplotlib
RAIZ=Path(__file__).resolve().parent
FIG=str(RAIZ/"figuras")+"/"
def _fuentes():
    """Carlito (compacta, la usada en el PDF entregado) si está instalada; si no, DejaVu Sans de matplotlib."""
    for d in ("/usr/share/fonts/truetype/crosextra","/usr/share/fonts/truetype/carlito","/usr/share/fonts/carlito"):
        if all((Path(d)/f"Carlito-{v}.ttf").exists() for v in ("Regular","Bold","Italic","BoldItalic")):
            return {n:str(Path(d)/f"Carlito-{v}.ttf") for n,v in (("C","Regular"),("C-B","Bold"),("C-I","Italic"),("C-BI","BoldItalic"))}
    m=Path(matplotlib.get_data_path())/"fonts"/"ttf"
    print("Aviso: Carlito no está instalada; se usa DejaVu Sans y el informe puede ocupar una página más.")
    return {"C":str(m/"DejaVuSans.ttf"),"C-B":str(m/"DejaVuSans-Bold.ttf"),"C-I":str(m/"DejaVuSans-Oblique.ttf"),"C-BI":str(m/"DejaVuSans-BoldOblique.ttf")}
for n,p in _fuentes().items(): pdfmetrics.registerFont(TTFont(n,p))
pdfmetrics.registerFontFamily("C",normal="C",bold="C-B",italic="C-I",boldItalic="C-BI")
INK=colors.HexColor("#1f2329"); MUT=colors.HexColor("#5b616a"); BLUE=colors.HexColor("#257de0"); ORG=colors.HexColor("#f47230"); LINE=colors.HexColor("#d9dce0"); SOFT=colors.HexColor("#f3f6fb")
def S(n,**k):
    d=dict(fontName="C",fontSize=9.8,leading=12.8,textColor=INK); d.update(k); return ParagraphStyle(n,**d)
body=S("b",alignment=TA_JUSTIFY,spaceAfter=5)
h1=S("h1",fontName="C-B",fontSize=13.5,leading=16,textColor=BLUE,spaceBefore=9,spaceAfter=4,keepWithNext=1)
h2=S("h2",fontName="C-B",fontSize=10.5,leading=13,spaceBefore=5,spaceAfter=2,keepWithNext=1)
cap=S("cap",fontSize=8.3,leading=10.6,textColor=MUT,spaceAfter=7)
small=S("sm",fontSize=8.8,leading=11.4,textColor=MUT)
cell=S("cell",fontSize=8.8,leading=11)
cellb=S("cellb",fontName="C-B",fontSize=8.8,leading=11)
bul=S("bul",alignment=TA_LEFT,leftIndent=12,bulletIndent=2,spaceAfter=2.5)
def P(t,s=body): return Paragraph(t,s)
def B(t): return Paragraph(t,bul,bulletText="•")
W=letter[0]-4.4*cm

def footer(c,d):
    c.saveState(); c.setFont("C",8); c.setFillColor(MUT)
    c.drawString(2.2*cm,1.3*cm,"Inasistencia escolar y riesgo educativo por manzana · Guanajuato")
    c.drawRightString(letter[0]-2.2*cm,1.3*cm,f"{d.page}"); c.setStrokeColor(LINE); c.line(2.2*cm,1.75*cm,letter[0]-2.2*cm,1.75*cm); c.restoreState()
def cover(c,d):
    c.saveState(); c.setFillColor(BLUE); c.rect(0,letter[1]-0.9*cm,letter[0],0.9*cm,stroke=0,fill=1)
    c.setFillColor(ORG); c.rect(2.2*cm,letter[1]-4.3*cm,1.6*cm,0.14*cm,stroke=0,fill=1); c.restoreState()
doc=BaseDocTemplate(str(RAIZ/"Informe_Inasistencia_Escolar_Guanajuato.pdf"),pagesize=letter,leftMargin=2.2*cm,rightMargin=2.2*cm,topMargin=2*cm,bottomMargin=2.2*cm,
    title="Inasistencia escolar y riesgo educativo por manzana en Guanajuato",author="Marco Percastre",subject="Módulo 6 (M6-NOSQL) – Diplomado en bases de datos SQL y NoSQL en la nube, IIMAS-UNAM")
fr=Frame(doc.leftMargin,doc.bottomMargin,W,letter[1]-doc.topMargin-doc.bottomMargin,id="f",leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover",[fr],onPage=cover),PageTemplate("main",[fr],onPage=footer)])

def fig(path,w,h): return Image(path,width=w,height=h)
def tab(rows,widths,head=True):
    t=Table(rows,colWidths=widths,hAlign="LEFT",repeatRows=1 if head else 0)
    st=[("VALIGN",(0,0),(-1,-1),"TOP"),("LINEBELOW",(0,0),(-1,-1),0.4,LINE),("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3),("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4)]
    if head: st+= [("BACKGROUND",(0,0),(-1,0),SOFT),("LINEBELOW",(0,0),(-1,0),0.8,BLUE)]
    t.setStyle(TableStyle(st)); return t

def _sens_tabla():
    """Tabla 1 a partir de analisis/glm_sensibilidad_contexto.json (si no existe, se omite)."""
    f = RAIZ.parent / "analisis" / "glm_sensibilidad_contexto.json"
    if not f.exists():
        return Spacer(1, 1)
    import json
    m = json.loads(f.read_text(encoding="utf-8"))["modelos"]
    filas = [[P("Nivel (k)",cellb),P("EDU40 oficial",cellb),P("EDU40 ampliado",cellb),P("Lejos oficial",cellb),P("Lejos ampliado (IC 95% AGEB)",cellb),P("Δ AIC",cellb),P("Δ devianza",cellb)]]
    for nivel in ("preescolar","primaria","secundaria"):
        for k in (1,2):
            o,a,g = (m[v][f"k{k}_{nivel}"] for v in ("oficial_muestra","ampliado","ampliado_ageb"))
            lej = "lejos_"+nivel
            filas.append([P(f"{nivel.capitalize()} ({k})",cell),P(f"{o['coefs']['EDU40_R']['or']:.2f}",cell),P(f"{a['coefs']['EDU40_R']['or']:.2f}",cell),
                          P(f"{o['coefs'][lej]['or']:.2f}",cell),
                          P(f"{a['coefs'][lej]['or']:.2f} ({g['coefs'][lej]['lo']:.2f}–{g['coefs'][lej]['hi']:.2f})",cell),
                          P(f"{a['aic']-o['aic']:+,.0f}",cell),P(f"{100*(a['reduccion_devianza']-o['reduccion_devianza']):+.1f} pts",cell)])
    return KeepTogether([tab(filas,[2.5*cm,1.9*cm,2.0*cm,1.9*cm,3.6*cm,1.6*cm,W-13.5*cm]),Spacer(1,3),P("<b>Tabla 1.</b> Razón de momios de la escolaridad de los adultos (<i>EDU40</i>) y de la escuela a más de 2 radios (<i>lejos</i>) en el modelo oficial y en el ampliado, sobre las mismas manzanas. Entre paréntesis, IC 95% con errores por AGEB.",cap)])
SENS_TABLA = _sens_tabla()

s=[]
# Portada
s+= [Spacer(1,3.0*cm),P("Módulo 6 (M6-NOSQL): Conceptos avanzados de bases de datos NoSQL · 40 horas",S("m",fontSize=10.5,textColor=MUT,leading=14)),Spacer(1,.6*cm),
 P("Inasistencia escolar y riesgo educativo por manzana en Guanajuato",S("t",fontName="C-B",fontSize=27,leading=31,textColor=INK)),Spacer(1,.4*cm),
 P("Un análisis con enfoque actuarial de los datos del Censo 2020 (SCINCE) y del DENUE, sobre MongoDB Atlas",S("st",fontSize=13.5,leading=18,textColor=MUT)),
 Spacer(1,4.3*cm),
 P("<b>Marco Percastre</b>",S("a",fontSize=13,leading=17)),Spacer(1,.15*cm),
 P("Diplomado: Manejo de bases de datos SQL y NoSQL en un entorno de nube",S("a2",fontSize=10.5,leading=14,textColor=MUT)),
 P("Programa de Educación Continua · Instituto de Investigaciones en Matemáticas Aplicadas y en Sistemas (IIMAS), UNAM",S("a3",fontSize=10.5,leading=14,textColor=MUT)),
 Spacer(1,.35*cm),P("16 de diciembre de 2026",S("d",fontSize=10.5,leading=14,textColor=MUT)),
 Spacer(1,2.2*cm),P("Repositorio: github.com/PercastreMarco/GeoBigData-INEGI_2022 (carpeta PROYECTO)",S("r",fontSize=8.8,textColor=MUT)),
 NextPageTemplate("main"),PageBreak()]

# Resumen
s+= [P("Resumen",h1),
 P("Se construyó una base de datos en MongoDB Atlas (nivel gratuito M0) con 58,549 manzanas urbanas de Guanajuato, a partir del Censo 2020 (SCINCE, INEGI) y de las escuelas del DENUE (05/2022). Sobre ella se definió un <b>índice de prioridad</b> por manzana con lógica actuarial (exposición, frecuencia suavizada, lejanía a la escuela y vulnerabilidad) y se aplicaron cinco análisis estadísticos. Cinco hallazgos:"),
 B("<b>Los casos se concentran.</b> El 10% de los niños de 3 a 14 años en las manzanas de mayor índice reúne entre 15.9% y 17.4% de quienes no asisten a la escuela. El 10% de las manzanas concentra entre 37% y 46% de los casos."),
 B("<b>La desigualdad está dentro de los municipios.</b> El municipio explica solo 2% a 3% de la variación de la tasa (ε² de Kruskal–Wallis), así que focalizar por manzana aporta más que por municipio."),
 B("<b>La lejanía actúa como umbral.</b> A más de 2 radios de cobertura la inasistencia sube (primaria 5.9% frente a 4.4%); por debajo de ese umbral es casi plana."),
 B("<b>La escolaridad de los adultos es el predictor más fuerte</b> en el modelo binomial: +1 desviación estándar baja los momios de no asistir hasta 0.56 en secundaria."),
 B("<b>Cinco perfiles de manzana.</b> Uno de ellos (G2) reúne 45% de los casos con 31% de los niños."),
 P("Todo se calculó con el valor suprimido por el INEGI igual a 1 y a 2, y se reporta el rango. Además, la tasa por AGEB coincide con la del CONAPO (ρ = 0.79) y el modelo binomial no cambia al agregar marginación y rezago social. Los resultados son asociaciones transversales, no causas.",body),
 Spacer(1,3)]

# 1 datos
s+= [P("1. Problema y datos",h1),
 P("<b>Pregunta.</b> ¿Dónde se concentra la inasistencia escolar de niños de 3 a 14 años en las zonas urbanas de Guanajuato, y qué la acompaña (escolaridad de los adultos, bienes de la vivienda, actividad económica, distancia a la escuela)? Con enfoque actuarial, cada manzana es un grupo de riesgo: la <i>exposición</i> es el número de niños en edad escolar por nivel y la <i>frecuencia</i>, la proporción que no asiste."),
 P("<b>Fuentes.</b> SCINCE 2020 a nivel manzana (INEGI), solo ámbito urbano, y DENUE 05/2022 para ubicar escuelas de preescolar, primaria y secundaria. Los archivos de origen tienen fecha de octubre de 2022 y se descargaron y extrajeron el 29 de noviembre de 2026. Como contexto se usaron además la marginación (CONAPO) y el rezago social (CONEVAL) por AGEB (sección 4.6). Los datos son agregados por manzana: no hay información personal."),
 P("<b>Supresión.</b> Por confidencialidad el INEGI no publica valores de 1 o 2 y en manzanas con una o dos viviendas habitadas solo muestra población y viviendas totales. De las 58,549 manzanas, 52,395 tienen exposición y 5,095 no tienen datos educativos. Entre 876 mil y 968 mil niños forman el universo y entre 122 mil y 167 mil no asisten, según el valor supuesto (1 o 2).")]

# 2 modelo, 3 indice
s+= [P("2. Modelo de datos, validación y búsqueda",h1),
 P("Los datos viven en colecciones de MongoDB con esquema validado y con decisiones de diseño documentadas en el repositorio. Para consultar por ubicación se decidió un esquema geoespacial con índices geoespaciales; la distancia a la escuela se mide en línea recta. Detalles en las carpetas <i>esquema</i> y <i>geoespacial</i>."),
 P("3. Índice de prioridad",h1),
 P("Para cada manzana y nivel se calcula la <b>exposición</b> (niños que asisten más los que no) y la <b>frecuencia</b> (proporción que no asiste), suavizada con credibilidad de Bühlmann–Straub para que las manzanas con pocos niños se acerquen al promedio del estado. El índice v1 es el promedio, con pesos iguales de 0.25, del percentil de cuatro componentes:"),
 tab([[P("Componente",cellb),P("Qué mide",cellb)],
      [P("Exposición",cell),P("Cuántos niños hay en edad escolar",cell)],
      [P("Frecuencia",cell),P("Proporción que no asiste, suavizada por credibilidad (K = 28.5 con el valor suprimido = 1)",cell)],
      [P("Lejanía",cell),P("Distancia a la escuela del nivel, en radios de cobertura (tope de 3)",cell)],
      [P("Vulnerabilidad",cell),P("Seis variables de escolaridad, actividad económica y bienes de la vivienda",cell)]],[3.1*cm,W-3.1*cm]),
 Spacer(1,5),
 P("<b>Robustez.</b> Con pesos distintos el orden casi no cambia: Spearman de 0.95 al dar 0.40 a la frecuencia y de 0.94 al dar 0.40 a la exposición. Quitar la vulnerabilidad sí lo mueve (Spearman 0.90; solo 54% de las 500 primeras manzanas se conservan), por eso se mantiene. Una versión alternativa (v2) da un orden casi idéntico (Spearman 0.99; 81% de coincidencia en las 500 primeras), así que v1 queda como la oficial. El índice expresa prioridad relativa, no una probabilidad.")]

# 4 resultados
s+= [P("4. Resultados de los cinco análisis",h1),
 P("Las preguntas del proyecto se responden de dos maneras: con consultas a la base (localizan y ordenan) y con análisis estadísticos (cuantifican qué tan concentrado está el problema, con qué incertidumbre y con qué factores se asocia). Las preguntas 2 (oferta alrededor de un punto) y 5 (búsqueda de escuelas por nombre) se resuelven solo con consultas (<i>geoespacial</i>, <i>consultas</i> y <i>busqueda</i>); la 1 y la 4 combinan ambas, y la 3 es solo estadística."),
 tab([[P("Pregunta del proyecto",cellb),P("Consulta a la base",cellb),P("Análisis estadístico",cellb)],
      [P("1. Brecha de cobertura",cell),P("Cobertura por manzana con $geoNear",cell),P("4.3 Distancia a la escuela; 4.5 Perfiles; 4.6 Robustez",cell)],
      [P("2. Oferta alrededor de un punto",cell),P("$near y $geoNear sobre escuelas",cell),P("No aplica",cell)],
      [P("3. Concentración territorial",cell),P("No aplica",cell),P("4.1 Concentración; 4.2 Diferencias entre municipios",cell)],
      [P("4. Riesgo combinado y 50 prioritarias",cell),P("Prioritarias por municipio con el índice",cell),P("4.4 Modelo binomial; 4.5 Perfiles; 4.6 Contexto por AGEB",cell)],
      [P("5. Búsqueda de escuelas por nombre",cell),P("Índice de texto sobre el nombre",cell),P("No aplica",cell)]],[5.4*cm,5.6*cm,W-11.0*cm]),
 Spacer(1,5),
 P("4.1 Concentración",h2),
 P("La curva de concentración ordena a los niños de mayor a menor índice y acumula a los que no asisten. Si el índice no separara, la curva sería la diagonal. El Gini es de 0.25 con el valor suprimido igual a 1 (IC 95%: 0.250 a 0.257) y de 0.21 con 2 (0.208 a 0.214). La separación es menor que la de la frecuencia suavizada sola (Gini 0.37 y 0.33), porque el índice también pondera lejanía y vulnerabilidad."),
 Table([[fig(FIG+"f1_concentracion.png",W*0.44,W*0.44*3.1/3.4),
   [P("<b>Figura 1.</b> Curva de concentración del índice.",cap),
    tab([[P("Medida",cellb),P("= 1",cellb),P("= 2",cellb)],
         [P("Gini del índice",cell),P("0.25",cell),P("0.21",cell)],
         [P("Casos en el 10% de los niños de mayor índice",cell),P("17.4%",cell),P("15.9%",cell)],
         [P("Casos concentrados en el 10% de las manzanas",cell),P("45.5%",cell),P("36.9%",cell)],
         [P("Manzanas sin casos",cell),P("35.1%",cell),P("35.1%",cell)]],[3.6*cm,1.15*cm,1.15*cm]),
    P("Columnas: valor suprimido igual a 1 o a 2. IC por bootstrap (300 réplicas, semilla 2022).",cap)]]],
   colWidths=[W*0.5,W*0.5],style=[("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0)]),

 P("4.2 Diferencias entre municipios",h2),
 P("Con la prueba de Kruskal–Wallis sobre manzanas con al menos 10 niños, el municipio explica solo 2% a 3% de la variación de la tasa (ε² = 0.03 con el valor suprimido igual a 1) y 8% a 10% de la del índice. Entre los municipios con al menos 30 manzanas, los de mayor tasa agrupada con el valor 1 son los de clave 025 (Purísima del Rincón, 18.1%) y 031 (San Francisco del Rincón, 17.4%); León (clave 020) tiene 14.7%. Una política por municipio omitiría la mayor parte de la desigualdad, que ocurre entre manzanas del mismo municipio."),
 P("4.3 Distancia a la escuela",h2),
 P("La correlación de Spearman entre la distancia y la tasa de cada manzana es casi nula (|ρ| ≤ 0.05), pero al agrupar por bandas aparece un umbral. En primaria, a más de 2 radios la tasa es 5.9% frente a 4.4% de las manzanas a 0.5 radios o menos (1.33 veces); en preescolar es 43.6% frente a 37.2% (1.17 veces). En secundaria no es concluyente, porque solo 149 manzanas están a más de 2 radios y el intervalo es muy amplio. Los radios son de 1 km en preescolar y primaria y de 3 km en secundaria (Figura 2)."),
 P("4.4 Modelo binomial",h2),
 P("Se ajustó un modelo logístico binomial por nivel con errores estándar robustos agrupados por municipio. Las variables salieron de un análisis exploratorio previo (VIF máximo de 3.9). Los modelos usan 66% a 72% de las manzanas, las que tienen datos completos en las predictoras (12,193 en preescolar, 21,330 en primaria y 13,091 en secundaria). La escolaridad posbásica de los adultos es el predictor más fuerte: +1 desviación estándar multiplica los momios de no asistir por 0.73 (preescolar), 0.76 (primaria) y 0.56 (secundaria). Tener la escuela a más de 2 radios los eleva en primaria (OR 1.67; IC 95%: 1.35 a 2.06) y en preescolar (1.26; 1.15 a 1.38), pero no es concluyente en secundaria (0.79; 0.39 a 1.62). La capacidad explicativa es modesta (pseudo-R² de 0.03 a 0.15; Figura 3)."),
 fig(FIG+"f2_distancia.png",W*0.85,W*0.85*2.5/7.0),
 P("<b>Figura 2.</b> Tasa de inasistencia (%) por banda de distancia, con valor suprimido = 1. Barras de error: IC 95% de Wilson; en naranja, más de 2 radios.",cap),
 fig(FIG+"f3_glm.png",W,W*2.9/7.0),
 P("<b>Figura 3.</b> Razón de momios con IC 95% (valor suprimido = 1). En gris, no significativa tras corregir por comparaciones múltiples (q ≥ 0.05). Una razón menor que 1 indica menores momios de no asistir.",cap),
 P("4.5 Perfiles de manzana (KMeans)",h2),
 P("Con KMeans sobre los cuatro componentes se eligieron cinco grupos (k = 5), que son estables entre semillas (ARI mínimo de 0.98). La estructura es débil (silhouette de 0.22), por lo que los grupos leen un continuo y no son clases naturales. El grupo G2 (exposición, frecuencia y vulnerabilidad altas, y escuela cercana) reúne 45% de los casos con 31% de los niños; el G1, con el mayor índice medio, combina frecuencia, lejanía y vulnerabilidad altas y reúne 22% de los casos con 16% de los niños."),
 Table([[fig(FIG+"f4_clusters.png",W*0.44,W*0.44*3.1/3.4),
   [P("<b>Figura 4.</b> Peso de cada perfil en niños y en casos.",cap),
    tab([[P("Grupo",cellb),P("Manzanas",cellb),P("Tasa",cellb),P("Perfil",cellb)],
     [P("G1",cell),P("10,477",cell),P("21.9%",cell),P("frecuencia, lejanía y vulnerabilidad altas",cell)],
     [P("G2",cell),P("10,183",cell),P("22.6%",cell),P("exposición, frecuencia y vulnerabilidad altas; lejanía baja",cell)],
     [P("G3",cell),P("10,707",cell),P("8.2%",cell),P("exposición alta, frecuencia baja",cell)],
     [P("G4",cell),P("10,171",cell),P("10.1%",cell),P("lejanía alta, vulnerabilidad baja",cell)],
     [P("G5",cell),P("10,573",cell),P("14.2%",cell),P("exposición, lejanía y vulnerabilidad bajas",cell)]],[1.2*cm,1.7*cm,1.3*cm,3.9*cm]),
    P("Al cambiar el valor suprimido de 1 a 2, muchas manzanas cambian de grupo (ARI ≈ 0.57): los perfiles son más estables que la asignación de cada manzana.",cap)]]],
   colWidths=[W*0.5,W*0.5],style=[("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0)]),

 P("4.6 Validación externa y contexto por AGEB",h2),
 P("Se unieron a las manzanas, por la clave de AGEB, los indicadores de marginación urbana 2020 del CONAPO (96.7% de las manzanas y 99.4% de los niños) y de rezago social 2020 del CONEVAL (100%). Las AGEB que faltan son muy pequeñas. Tres resultados:"),
 B("<b>Validación de la tasa.</b> Entre 2,002 AGEB con al menos 30 niños, nuestra tasa se correlaciona 0.79 (valor suprimido = 1) y 0.83 (= 2) con el porcentaje de 6 a 14 años que no asiste del CONAPO. Los niveles difieren porque nosotros incluimos preescolar; ambas cifras vienen del mismo censo, así que confirman la consistencia pero no son una fuente independiente."),
 B("<b>El índice de prioridad sube con la marginación.</b> Su mediana por AGEB va de 0.46 (marginación muy baja) a 0.50, 0.59, 0.68 y 0.73 (muy alta). Parte de esa relación es esperable, porque ambos incluyen la inasistencia."),
 B("<b>Los índices completos no se usan como predictoras.</b> Contienen la inasistencia de 6 a 14 años y la falta de educación básica (ρ de −0.90 con el índice de marginación), es decir, la variable de resultado. Solo se probaron sus indicadores sin contenido educativo."),
 P("<b>Sensibilidad del modelo binomial.</b> Se repitió el modelo agregando diez indicadores no educativos de la AGEB (derechohabiencia, drenaje, electricidad, agua, piso de tierra, refrigerador, celular, hacinamiento, lavadora y teléfono fijo); otros tres se descartaron por colinealidad (VIF mayor que 5). La tabla compara el modelo oficial y el ampliado sobre las mismas manzanas. Las conclusiones se sostienen: la escolaridad de los adultos sigue siendo la predictora más fuerte y el umbral de más de 2 radios sigue asociado a más inasistencia en primaria y preescolar (también con errores agrupados por AGEB). La mejora del ajuste es pequeña (0.4 a 0.8 puntos de devianza). De las variables nuevas, solo la falta de refrigerador mantiene un efecto positivo claro, en secundaria (OR de 1.22 con k = 1); los signos de otras (por ejemplo, teléfono fijo y drenaje en secundaria) son inversos al esperado, algo típico de indicadores de bienes del hogar muy correlacionados. Por eso se conserva el modelo oficial y estas variables quedan como sensibilidad."),
 SENS_TABLA,

 P("5. Seguridad y privacidad",h1),
 P("Los datos son agregados por manzana y no contienen información personal; se clasificaron según su sensibilidad y se definieron roles con permisos mínimos. La conexión usa TLS obligatorio y el almacenamiento está cifrado en reposo (AES-256, cifrado de disco del proveedor, siempre activo). La lista de acceso por IP de Atlas tenía una entrada abierta (<font face='Courier'>0.0.0.0/0</font>) durante el desarrollo; el 8 de diciembre de 2026 se agregó la IP del equipo, se eliminó la entrada abierta y se verificó la conexión con los roles."),
 P("6. Reproducibilidad",h1),
 P("Un orquestador ejecuta los 29 pasos del flujo (carga, validación, índice, análisis y tablero) con verificaciones en MongoDB. La corrida completa tardó 15.6 minutos, terminó sin fallas y repitió con valores idénticos las métricas de control (Gini, ε², ρ de Spearman, tamaño del modelo y número de grupos). El repositorio incluye un tablero con el mapa de las 500 manzanas de mayor índice."),
 P("7. Limitaciones y conclusiones",h1),
 B("<b>Supresión.</b> Los valores de 1 o 2 se reportan como rango; esa incertidumbre es distinta del error muestral. Las manzanas con una o dos viviendas no tienen datos educativos."),
 B("<b>Códigos −6 y −7.</b> Aparecen en los datos de origen sin significado documentado en el descriptor del INEGI (que solo describe «*» y «N/D»). Se asumió que son supresión de valores de 1 o 2 y se reporta el rango; con las manzanas de poca población el índice es menos preciso, pero la credibilidad les da menos peso."),
 B("<b>Asociación, no causa.</b> Los datos son transversales; no se afirma que acercar una escuela reduzca la inasistencia, y lo observado entre manzanas no vale necesariamente para un hogar concreto."),
 B("<b>Contexto por AGEB.</b> Marginación y rezago son valores de la AGEB y se repiten en todas sus manzanas (asociación ecológica); 3.3% de las manzanas no tienen dato de marginación y quedan fuera de la sensibilidad."),
 B("<b>Distancia y cobertura.</b> La distancia es en línea recta, sin tiempo de viaje ni distinción entre escuela pública y privada. Solo hay zonas urbanas."),
 B("<b>Índice.</b> Los pesos iguales son por transparencia; la lista fina de manzanas es sensible a esa elección y sirve para priorizar zonas, no para decir que una manzana es peor que la contigua."),
 P("<b>Conclusión.</b> La inasistencia está concentrada y es más una desigualdad entre manzanas que entre municipios. Una focalización por manzana, que combine frecuencia, exposición y vulnerabilidad, y que reconozca el umbral de lejanía en primaria y preescolar, usa mejor los recursos que una por municipio. La arquitectura sobre MongoDB Atlas permitió hacerlo de forma reproducible y segura.",body),
 P("<b>Fuentes.</b> INEGI, Censo de Población y Vivienda 2020, Sistema para la Consulta de Información Censal (SCINCE) y su descriptor de archivos (fd_agebmza_urbana_cpv2020.pdf); INEGI, DENUE 05/2022; CONAPO, Índice de marginación urbana por AGEB 2020 y CONEVAL, Grado de rezago social por AGEB urbana 2020 (datos.gob.mx). Código y resultados: repositorio GeoBigData-INEGI_2022.",small)]
doc.build(s)
print("built")
