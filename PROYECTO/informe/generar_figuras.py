"""Genera las cuatro figuras del informe a partir de los JSON de PROYECTO/analisis.

Uso (desde la raíz del repositorio):  python PROYECTO/informe/generar_figuras.py
Salida: PROYECTO/informe/figuras/*.png
"""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
RAIZ=Path(__file__).resolve().parent
D=str(RAIZ.parent/"analisis")+"/"
SAL=RAIZ/"figuras"; SAL.mkdir(exist_ok=True)
# Inter si está instalada (como en el PDF entregado); si no, DejaVu Sans
_inter=[p for p in fm.findSystemFonts() if "Inter" in Path(p).name and "Display" not in Path(p).name]
for p in _inter: fm.fontManager.addfont(p)
FUENTE,TAM=("Inter",8.5) if _inter else ("DejaVu Sans",8)
plt.rcParams.update({"font.family":FUENTE,"font.size":TAM,"axes.spines.top":False,"axes.spines.right":False,
 "axes.edgecolor":"#b8bcc2","axes.labelcolor":"#3b4048","xtick.color":"#3b4048","ytick.color":"#3b4048","axes.titlesize":9,"axes.titleweight":"bold","axes.titlecolor":"#1f2329"})
B,O,G="#257de0","#f47230","#9aa0a8"
conc=json.load(open(D+"concentracion.json")); dist=json.load(open(D+"distancia_escuela.json"))
glm=json.load(open(D+"glm_binomial.json")); cl=json.load(open(D+"clusters_kmeans.json"))

# F1 concentración
fig,ax=plt.subplots(figsize=(3.4,3.1))
ax.plot([0,1],[0,1],color=G,lw=1,ls="--",label="Sin información (azar)")
for k,c,l in (("1",B,"Suprimido = 1"),("2",O,"Suprimido = 2")):
    x,y=conc["curva_indice"][k]["x"],conc["curva_indice"][k]["y"]
    ax.plot(x,y,color=c,lw=2,label=f'{l} · Gini {conc["resultados"][k]["indice de riesgo"]["gini"]:.2f}')
ax.set_xlabel("Proporción acumulada de niños (de mayor a menor índice)"); ax.set_ylabel("Proporción acumulada de no asistentes")
ax.set_xlim(0,1); ax.set_ylim(0,1); ax.set_aspect("equal"); ax.legend(frameon=False,fontsize=7.5,loc="lower right")
ax.xaxis.label.set_size(7.5); ax.yaxis.label.set_size(7.5)
fig.tight_layout(); fig.savefig(str(SAL/"f1_concentracion.png"),dpi=250); plt.close()

# F2 distancia
fig,axs=plt.subplots(1,3,figsize=(7.0,2.5))
for ax,n,t in zip(axs,("preescolar","primaria","secundaria"),("Preescolar","Primaria","Secundaria")):
    b=dist["resultados"]["1"][n]["bandas"]; x=np.arange(len(b))
    tasa=np.array([i["tasa"] for i in b])*100; lo=np.array([i["wilson"][0] for i in b])*100; hi=np.array([i["wilson"][1] for i in b])*100
    cols=[O if i["banda"].startswith(">") else B for i in b]
    ax.bar(x,tasa,color=cols,width=.62)
    ax.errorbar(x,tasa,yerr=[tasa-lo,hi-tasa],fmt="none",ecolor="#1f2329",capsize=2.5,lw=1)
    ax.set_xticks(x); ax.set_xticklabels([i["banda"].replace(" radio","").replace(" ","") for i in b],fontsize=7.5)
    ax.set_title(t,loc="left"); ax.set_xlabel("Distancia a la escuela (radios)",fontsize=7.5)
    for xi,t_ in zip(x,tasa): ax.text(xi,t_*0.5,f"{t_:.1f}",ha="center",color="white",fontsize=7.5,fontweight="bold")
axs[0].set_ylabel("No asiste (%)")
fig.tight_layout(); fig.savefig(str(SAL/"f2_distancia.png"),dpi=250); plt.close()

# F3 forest
lab={"ECO28_R":"No económicamente activa (ECO28)","EDU40_R":"Educación posbásica 15+ (EDU40)","EDU43_R":"Media superior 18+ (EDU43)",
"VIV82_R":"Bienes de la vivienda (VIV82)","VIV83_R":"Bienes de la vivienda (VIV83)","log_POB1":"Tamaño de la manzana (control)"}
orden=["EDU40_R","EDU43_R","ECO28_R","VIV82_R","VIV83_R","log_POB1","oferta","lejos"]
fig,axs=plt.subplots(1,3,figsize=(7.0,2.9),sharey=True)
for ax,n,t in zip(axs,("preescolar","primaria","secundaria"),("Preescolar","Primaria","Secundaria")):
    co={c["variable"]:c for c in glm["modelos"][f"k1_{n}"]["coefs"]}
    rows=[]
    for v in orden:
        key=v if v in co else f"{v}_{n}"
        if key in co: rows.append((v,co[key]))
    for i,(v,c) in enumerate(rows):
        sig=c["q"]<0.05
        col=(O if c["binaria"] else B) if sig else G
        ax.plot([c["or_lo"],c["or_hi"]],[i,i],color=col,lw=1.6); ax.plot(c["or"],i,"o",color=col,ms=4.5,mec="white",mew=.8)
    ax.axvline(1,color="#3b4048",lw=.8); ax.set_xscale("log"); ax.set_xticks([.5,.75,1,1.5,2]); ax.set_xticklabels(["0.5","0.75","1","1.5","2"],fontsize=7.5)
    ax.minorticks_off(); ax.set_title(t,loc="left"); ax.set_xlabel("Razón de momios (log)",fontsize=7.5)
    ax.set_yticks(range(len(orden))); ax.invert_yaxis(); ax.grid(axis="y",color="#eceef0",lw=.6); ax.set_axisbelow(True)
ylab=[lab.get(v,{"oferta":"Escuelas dentro del radio","lejos":"Escuela a más de 2 radios"}.get(v)) for v in orden]
axs[0].set_yticklabels(ylab,fontsize=7.2)
fig.tight_layout(); fig.savefig(str(SAL/"f3_glm.png"),dpi=250); plt.close()

# F4 clusters
p=cl["perfiles"]; x=np.arange(len(p)); w=.38
fig,ax=plt.subplots(figsize=(3.4,3.1))
a=[i["pct_ninos"]*100 for i in p]; b=[i["pct_casos"]*100 for i in p]
ax.bar(x-w/2,a,w,color=B,label="% de los niños"); ax.bar(x+w/2,b,w,color=O,label="% de los no asistentes")
for xi,v in zip(x-w/2,a): ax.text(xi,v+.8,f"{v:.0f}",ha="center",fontsize=7)
for xi,v in zip(x+w/2,b): ax.text(xi,v+.8,f"{v:.0f}",ha="center",fontsize=7)
ax.set_xticks(x); ax.set_xticklabels([f"G{i['grupo']}" for i in p]); ax.set_ylabel("%"); ax.set_ylim(0,52)
ax.legend(frameon=False,fontsize=7.5,loc="upper right"); ax.set_xlabel("Grupo (G1 = mayor índice medio)",fontsize=7.5)
fig.tight_layout(); fig.savefig(str(SAL/"f4_clusters.png"),dpi=250); plt.close()
print("ok")
