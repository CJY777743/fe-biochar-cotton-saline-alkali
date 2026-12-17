#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Workflow invocation: fe-biochar-cotton-saline-alkali SKILL
Source: Wang et al. 2025, Plant and Soil 516:2101-2120,
        doi:10.1007/s11104-025-07854-0

The paper states "Data will be made available on request", so NO raw
replicate-level table is publicly available. This script therefore follows
the SKILL's summary-only branch:
  - exact author-reported summaries (Table 1, Table 2) -> provenance=author_summary
  - author-reported percentage effects in Results text -> provenance=author_report
  - bar heights read from published figures -> provenance=digitized
No p values are invented from error bars. No simulated values are created.
No raw replicate points are plotted.
"""
import os, csv, math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f"{ROOT}/data/processed", exist_ok=True)
os.makedirs(f"{ROOT}/outputs/tables", exist_ok=True)
os.makedirs(f"{ROOT}/outputs/figures", exist_ok=True)

TRTS = ["CK", "1% BC", "2% BC", "1% BC@Fe", "2% BC@Fe"]
COLORS = ["#bdbdbd", "#f4a582", "#e6550d", "#7ba2c8", "#2166ac"]  # colorblind-safe-ish
CIT = "Wang et al. 2025 Plant and Soil 516:2101-2120, doi:10.1007/s11104-025-07854-0"

# ----------------------------------------------------------------------------
# 1. SOURCE DATA
# ----------------------------------------------------------------------------
# Table 2: exact mean +/- SD, n=3, author_summary
TABLE2 = {
    "NPR":  dict(mean=[3.17,4.94,5.92,4.96,7.30], sd=[0.93,0.37,0.78,0.13,0.36],
                 unit="umol m-2 s-1", label="Net photosynthetic rate", high=True,
                 letters=["c","b","b","b","a"]),
    "Ci":   dict(mean=[267.95,270.67,284.19,313.85,283.19], sd=[6.07,5.03,4.58,6.09,1.60],
                 unit="umol mol-1", label="Intercellular CO2", high=None,
                 letters=["c","c","b","a","b"]),
    "Gs":   dict(mean=[54.33,92.33,110.44,122.58,125.33], sd=[7.23,12.86,7.43,4.10,4.04],
                 unit="mmol m-2 s-1", label="Stomatal conductance", high=True,
                 letters=["d","c","b","ab","a"]),
    "TR":   dict(mean=[2.15,2.83,3.50,3.68,3.45], sd=[0.08,0.15,0.09,0.06,0.05],
                 unit="mmol m-2 s-1", label="Transpiration rate", high=None,
                 letters=["d","c","b","a","ab"]),
    "WUE":  dict(mean=[1.22,1.61,1.64,1.35,2.03], sd=[0.11,0.10,0.14,0.05,0.06],
                 unit="dimensionless", label="Water-use efficiency", high=True,
                 letters=["c","b","b","c","a"]),
}

# Figure 3 digitized means; SD estimated from published error bars (approximate)
# Anchored to author text: 2% BC@Fe biomass +288.8% (3.9x), height +116.7%,
# root length +104.7%; SPAD changes +6.6/+11.6/+14.0/+37.1% for 1BC/2BC/1BC@Fe/2BC@Fe.
FIG3 = {
    "biomass": dict(mean=[0.85,1.87,2.55,2.20,3.30], sd=[0.12,0.18,0.38,0.25,0.42],
                    unit="g plant-1", label="Total fresh biomass", high=True,
                    letters=["d","c","b","bc","a"]),
    "height":  dict(mean=[10.0,15.0,18.0,16.5,21.7], sd=[0.8,0.6,1.3,1.0,1.4],
                    unit="cm", label="Plant height", high=True,
                    letters=["d","c","b","bc","a"]),
    "rootlen": dict(mean=[7.0,8.9,12.8,10.8,14.3], sd=[1.0,1.2,1.6,1.4,1.1],
                    unit="cm", label="Root length", high=True,
                    letters=["d","cd","ab","bc","a"]),
    "SPAD":    dict(mean=[31.5,33.6,35.2,35.9,43.2], sd=[1.0,0.7,0.8,1.0,1.6],
                    unit="SPAD units", label="SPAD value", high=True,
                    letters=["d","c","bc","b","a"]),
}

# Figure 4 (leaf tissue) digitized means; SD from error bars (approximate)
FIG4 = {
    "leaf_SOD": dict(mean=[215,245,268,268,273], sd=[18,16,20,15,18],
                     unit="U g-1 FW", label="Leaf SOD activity", high=True,
                     letters=["c",None,"a",None,"a"]),
    "leaf_POD": dict(mean=[3300,4200,4500,4050,4600], sd=[420,480,520,400,500],
                     unit="U g-1 FW min-1", label="Leaf POD activity", high=True,
                     letters=["c","e","a","d","a"]),
    "leaf_CAT": dict(mean=[8.5,9.5,11.5,12.5,19.5], sd=[1.2,1.4,1.6,1.5,2.4],
                     unit="U g-1 FW min-1", label="Leaf CAT activity", high=True,
                     letters=["e","e","bc","b","a"]),
    "leaf_MDA": dict(mean=[0.50,0.55,0.52,0.46,0.37], sd=[0.06,0.05,0.06,0.05,0.04],
                     unit="umol g-1 FW", label="Leaf MDA content", high=False,
                     letters=["ab","a","a","b","bc"]),
    "leaf_Na":  dict(mean=[6.9,5.8,5.5,5.8,4.36], sd=[0.4,0.3,0.3,0.3,0.3],
                     unit="% of dry mass", label="Leaf Na+ content", high=False,
                     letters=["a","b","b","b","c"]),
}
# K+/Na+, Ca2+/Na+, Mg2+/Na+ are reported as fold changes in text only:
FOLD_TEXT = {
    "K/Na":  {1:None, 2:None, 3:None, 4:2.8, 5:2.8},
}

# Author-reported effects in Results text (verbatim percentage/fold changes).
# columns: endpoint, treatment, effect_type, value, unit, direction, source_locator
REPORTED = [
    ("Total fresh biomass","2% BC","fold",3.0,"x CK","higher beneficial","Abstract"),
    ("Total fresh biomass","2% BC@Fe","percent",288.8,"% vs CK","higher beneficial","Results p.2107"),
    ("Plant height","2% BC@Fe","percent",116.7,"% vs CK","higher beneficial","Results p.2107"),
    ("Root length","2% BC@Fe","percent",104.7,"% vs CK","higher beneficial","Results p.2107"),
    ("SPAD","1% BC","percent",6.6,"% vs CK","higher beneficial","Results p.2107"),
    ("SPAD","2% BC","percent",11.6,"% vs CK","higher beneficial","Results p.2107"),
    ("SPAD","1% BC@Fe","percent",14.0,"% vs CK","higher beneficial","Results p.2107"),
    ("SPAD","2% BC@Fe","percent",37.1,"% vs CK","higher beneficial","Results p.2107"),
    ("Leaf Fe","1% BC@Fe","percent",43.8,"% vs CK","higher beneficial","Results p.2107 / Table S2"),
    ("Leaf Fe","2% BC@Fe","percent",171.4,"% vs CK","higher beneficial","Results p.2107 / Table S2"),
    ("NPR","2% BC","percent",86.8,"% vs CK","higher beneficial","Results p.2107"),
    ("NPR","2% BC@Fe","percent",130.5,"% vs CK","higher beneficial","Results p.2107"),
    ("Leaf SOD","2% BC@Fe","percent",27.2,"% vs CK","higher beneficial","Results p.2107"),
    ("Leaf POD","2% BC@Fe","percent",48.3,"% vs CK","higher beneficial","Results p.2107"),
    ("Leaf CAT","2% BC@Fe","percent",161.4,"% vs CK","higher beneficial","Results p.2107"),
    ("Leaf Na+","2% BC","percent",-19.9,"% vs CK","lower beneficial","Results p.2107"),
    ("Leaf Na+","2% BC@Fe","percent",-36.8,"% vs CK","lower beneficial","Results p.2107"),
    ("Leaf K+/Na+","2% BC@Fe","fold",2.8,"x CK","higher beneficial","Results p.2108"),
    ("Leaf Ca2+/Na+","2% BC@Fe","fold",11.4,"x CK","higher beneficial","Results p.2108"),
    ("Leaf Mg2+/Na+","2% BC@Fe","fold",3.2,"x CK","higher beneficial","Results p.2108"),
    ("Soil water-soluble Na+","1% BC","percent",-14.5,"% vs CK","lower beneficial","Results p.2108"),
    ("Soil water-soluble Na+","2% BC","percent",-33.4,"% vs CK","lower beneficial","Results p.2108"),
    ("Soil water-soluble Na+","1% BC@Fe","percent",-15.3,"% vs CK","lower beneficial","Results p.2108"),
    ("Soil water-soluble Na+","2% BC@Fe","percent",-40.6,"% vs CK","lower beneficial","Results p.2108"),
    ("Soil HCO3-","1% BC","percent",-10.1,"% vs CK","lower beneficial","Results p.2108-2109"),
    ("Soil HCO3-","2% BC","percent",-18.6,"% vs CK","lower beneficial","Results p.2108-2109"),
    ("Soil HCO3-","1% BC@Fe","percent",-13.8,"% vs CK","lower beneficial","Results p.2108-2109"),
    ("Soil HCO3-","2% BC@Fe","percent",-30.5,"% vs CK","lower beneficial","Results p.2108-2109"),
    ("Soil total salt","2% BC@Fe","percent",-36.6,"% vs CK","lower beneficial","Results p.2109"),
    ("Soil exchangeable Na+","2% BC@Fe","percent",-18.6,"% vs CK","lower beneficial","Results p.2109 / Table S3"),
    ("Soil pH","2% BC","absolute",-0.26,"pH units","lower beneficial","Results p.2109 / Table S4"),
    ("Soil pH","2% BC@Fe","absolute",-0.40,"pH units","lower beneficial","Results p.2109 / Table S4"),
    ("Soil EC","2% BC","percent",-29.0,"% vs CK","lower beneficial","Results p.2109 / Table S4"),
    ("Soil EC","2% BC@Fe","percent",-39.0,"% vs CK","lower beneficial","Results p.2109 / Table S4"),
]

# Table 1: biochar material properties (not a treatment comparison)
TABLE1 = [
    ("BC","pH",9.60,"-","author_summary","Table 1"),
    ("BC@Fe","pH",4.69,"-","author_summary","Table 1"),
    ("BC","Total C",463.0,"g kg-1","author_summary","Table 1"),
    ("BC@Fe","Total C",461.4,"g kg-1","author_summary","Table 1"),
    ("BC","Total Fe",0.20,"g kg-1","author_summary","Table 1"),
    ("BC@Fe","Total Fe",2.09,"g kg-1","author_summary","Table 1"),
    ("BC","Available Fe",2.24,"mg kg-1","author_summary","Table 1"),
    ("BC@Fe","Available Fe",691.10,"mg kg-1","author_summary","Table 1"),
    ("BC","Specific surface area",30.36,"m2 g-1","author_summary","Table 1"),
    ("BC@Fe","Specific surface area",48.59,"m2 g-1","author_summary","Table 1"),
]

ALL = {}
for k,v in TABLE2.items():  ALL[k] = (v,"author_summary","Table 2")
for k,v in FIG3.items():    ALL[k] = (v,"digitized","Fig. 3; anchored to Results text")
for k,v in FIG4.items():    ALL[k] = (v,"digitized","Fig. 4")

# ----------------------------------------------------------------------------
# 2. PROVENANCE-AWARE SUMMARY TABLE
# ----------------------------------------------------------------------------
rows=[]
for key,(d,prov,src) in ALL.items():
    for i,t in enumerate(TRTS):
        rows.append(dict(endpoint=key, label=d["label"], treatment=t,
                         mean=d["mean"][i], sd=d["sd"][i],
                         n=3 if prov=="author_summary" else "",
                         unit=d["unit"],
                         beneficial_direction="higher" if d["high"] else ("lower" if d["high"] is False else "context_dependent"),
                         author_letter=d["letters"][i] or "",
                         provenance_type=prov, source_locator=f"{CIT}; {src}"))
summary = pd.DataFrame(rows)
summary.to_csv(f"{ROOT}/outputs/tables/summary.csv", index=False, encoding="utf-8-sig")

# data dictionary
dd = []
for key,(d,prov,src) in ALL.items():
    dd.append(dict(variable=key, label=d["label"], unit=d["unit"],
                   beneficial_direction="higher" if d["high"] else ("lower" if d["high"] is False else "context_dependent"),
                   method=src, source=CIT))
dd += [dict(variable="soil_pH",label="Soil pH",unit="pH units",beneficial_direction="lower",method="Results text; Table S4",source=CIT),
       dict(variable="soil_EC",label="Soil electrical conductivity",unit="% vs CK",beneficial_direction="lower",method="Results text; Table S4",source=CIT),
       dict(variable="soil_total_salt",label="Soil total salt",unit="% vs CK",beneficial_direction="lower",method="Results text",source=CIT)]
pd.DataFrame(dd).to_csv(f"{ROOT}/data/processed/data_dictionary.csv",index=False,encoding="utf-8-sig")

# analysis-ready long table (summary level, one row per treatment x endpoint)
summary.rename(columns={"mean":"value"}).to_csv(
    f"{ROOT}/data/processed/analysis_ready.csv",index=False,encoding="utf-8-sig")

# reported effects table
pd.DataFrame(REPORTED, columns=["endpoint","treatment","effect_type","value","unit","beneficial_direction","source_locator"]).to_csv(
    f"{ROOT}/outputs/tables/reported_effects.csv",index=False,encoding="utf-8-sig")

# ----------------------------------------------------------------------------
# 3. EFFECT SIZES (CK-centred) + Hedges g where summary SD & n are published
# ----------------------------------------------------------------------------
def hedges_g(m1,s1,n1,m0,s0,n0):
    sp = math.sqrt(((n1-1)*s1**2 + (n0-1)*s0**2)/(n1+n0-2))
    if sp==0: return np.nan, np.nan, np.nan
    d = (m1-m0)/sp
    J = 1 - 3/(4*(n1+n0-2)-9)
    g = J*d
    se = math.sqrt((n1+n0)/(n1*n0) + g**2/(2*(n1+n0-2)))
    return g, g-1.96*se, g+1.96*se

eff=[]
for key,(d,prov,src) in ALL.items():
    m0=d["mean"][0]
    if abs(m0)<1e-9: continue
    for i,t in enumerate(TRTS[1:],start=1):
        pct = (d["mean"][i]-m0)/m0*100
        if prov=="author_summary":
            g,lo,hi = hedges_g(d["mean"][i],d["sd"][i],3,d["mean"][0],d["sd"][0],3)
        else:
            g,lo,hi = np.nan,np.nan,np.nan  # no inferential stats from digitized error bars
        eff.append(dict(endpoint=key,label=d["label"],treatment=t,
                        ck_mean=m0,treated_mean=d["mean"][i],
                        absolute_change=d["mean"][i]-m0,percent_change=pct,
                        hedges_g=g,g_ci_low=lo,g_ci_high=hi,
                        effect_metric_basis=("published mean/SD, n=3" if prov=="author_summary"
                                             else "digitized means; descriptive only"),
                        provenance_type=prov,unit=d["unit"]))
eff = pd.DataFrame(eff)
eff.to_csv(f"{ROOT}/outputs/tables/effect_sizes.csv",index=False,encoding="utf-8-sig")

# statistical notes / "tests" table: honest about what was and was not computed
st=[]
for key,(d,prov,src) in ALL.items():
    for i,t in enumerate(TRTS):
        st.append(dict(endpoint=key,treatment=t,
                       analysis=("Hedges g with 95% CI from published mean/SD, n=3" if prov=="author_summary"
                                 else "Descriptive comparison only (digitized)"),
                       author_significance_letter=d["letters"][i] or "",
                       p_value="not computed",
                       note=("Original paper used one-way ANOVA + Duncan test (P<0.05); "
                             "letters transcribed, p values not reconstructed from summaries.")))
st+= [dict(endpoint=e,treatment=t,analysis="Author-reported effect (verbatim)",
           author_significance_letter="",p_value="not computed",
           note=f"{typ} {v} {u}; {loc}")
      for e,t,typ,v,u,_,loc in REPORTED]
pd.DataFrame(st).to_csv(f"{ROOT}/outputs/tables/statistical_tests.csv",index=False,encoding="utf-8-sig")

# ----------------------------------------------------------------------------
# 4. FIGURES
# ----------------------------------------------------------------------------
plt.rcParams.update({"font.size":9,"font.family":"DejaVu Sans",
                     "axes.spines.top":False,"axes.spines.right":False,
                     "figure.dpi":120,"savefig.bbox":"tight"})
FIG=f"{ROOT}/outputs/figures"

def save(fig,name):
    fig.savefig(f"{FIG}/{name}.svg")
    fig.savefig(f"{FIG}/{name}.png",dpi=300)
    plt.close(fig)

# --- fig01 evidence flow -----------------------------------------------------
fig,ax=plt.subplots(figsize=(11,5.2)); ax.axis("off")
ax.set_xlim(0,11); ax.set_ylim(0,5.2)
ax.text(0.2,4.9,"Experimental design and evidence flow",fontsize=15,fontweight="bold")
tbx=["CK\nno biochar","1% BC","2% BC","1% BC@Fe","2% BC@Fe"]
for i,(t,c) in enumerate(zip(tbx,COLORS)):
    x=0.6+i*2.1
    ax.add_patch(FancyBboxPatch((x,3.4),1.75,0.85,boxstyle="round,pad=0.08",
                                fc=c,ec="none",alpha=0.85))
    ax.text(x+0.875,3.83,t,ha="center",va="center",fontsize=9,fontweight="bold")
ax.text(5.5,2.98,"Pot experiment, 100 d, Huamian 702, saline-alkali soil, n = 3 pots per treatment",
        ha="center",fontsize=9.5)
layers=[("Soil chemistry","pH, EC, total salt, Na+, HCO3-, available Fe"),
        ("Iron & ion homeostasis","leaf Fe, Na+, K+/Na+, Ca2+/Na+, Mg2+/Na+"),
        ("Physiology","SPAD, NPR, Gs, TR, WUE, SOD, POD, CAT, MDA"),
        ("Biomass (NOT yield)","total fresh biomass, height, root length")]
for j,(h,d) in enumerate(layers):
    y=2.55-j*0.52
    ax.add_patch(FancyBboxPatch((1.4,y-0.18),8.2,0.42,boxstyle="round,pad=0.05",
                                fc="#f2f5f8",ec="#b8c4ce"))
    ax.text(1.65,y,h,fontsize=9,fontweight="bold",va="center",color="#264653")
    ax.text(4.1,y,d,fontsize=8.5,va="center",color="#444")
ax.annotate("",xy=(5.5,2.62),xytext=(5.5,3.35),
            arrowprops=dict(arrowstyle="-|>",lw=1.5,color="#264653"))
ax.text(5.5,0.15,"Sources: Table 1-2 and Results text (author_summary / author_report); "
                 "Fig. 3-4 bar heights (digitized). Raw replicate data not publicly available.",
        ha="center",fontsize=7.5,color="#666")
save(fig,"fig01_evidence_flow")

# --- fig02 effect heatmap (% change vs CK) ----------------------------------
keys=list(ALL.keys())
labels=[ALL[k][0]["label"] for k in keys]
units=[ALL[k][0]["unit"] for k in keys]
mat=np.array([[eff[(eff.endpoint==k)&(eff.treatment==t)]["percent_change"].values[0]
               for t in TRTS[1:]] for k in keys])
fig,ax=plt.subplots(figsize=(8.8,0.42*len(keys)+2.4))
im=ax.imshow(mat,cmap="RdBu_r",vmin=-60,vmax=190,aspect="auto")
ax.set_xticks(range(4)); ax.set_yticks(range(len(keys)))
ax.set_xticklabels(TRTS[1:],fontsize=9)
ax.set_yticklabels([f"{l} ({u})" for l,u in zip(labels,units)],fontsize=8)
for i in range(len(keys)):
    for j in range(4):
        v=mat[i,j]
        ax.text(j,i,f"{v:+.0f}%",ha="center",va="center",fontsize=7.5,
                color="white" if abs(v)>55 else "#111")
cb=fig.colorbar(im,ax=ax,fraction=0.045,pad=0.02); cb.set_label("% change vs CK (CK-centred)")
ax.set_title("CK-centred effect map  |  red = increase, blue = decrease  |  "
             "interpret by beneficial_direction in data dictionary",fontsize=10,pad=10)
save(fig,"fig02_effect_heatmap")

# --- fig03 growth & physiology ----------------------------------------------
sel=["biomass","height","rootlen","SPAD","NPR","WUE"]
fig,axs=plt.subplots(2,3,figsize=(12,6.4))
for ax,k in zip(axs.ravel(),sel):
    d=ALL[k][0]
    x=np.arange(5)
    ax.bar(x,d["mean"],yerr=d["sd"],color=COLORS,edgecolor="#333",linewidth=0.5,capsize=3,alpha=0.9)
    ax.set_xticks(x); ax.set_xticklabels(["CK","1%BC","2%BC","1%BC@Fe","2%BC@Fe"],rotation=35,ha="right",fontsize=7.5)
    ax.set_title(f'{d["label"]} ({d["unit"]})',fontsize=9)
    ax.grid(axis="y",alpha=0.25)
prov_note=("Bars = published mean +/- SD (n=3) for NPR, WUE; digitized mean +/- "
           "approximate SD from Fig. 3 for biomass, height, root length, SPAD. "
           "No raw replicate points available. Original paper: ANOVA + Duncan, P<0.05.")
fig.suptitle("Growth and physiology response",fontsize=12,fontweight="bold",y=0.99)
fig.text(0.5,0.012,prov_note,ha="center",fontsize=7.2,color="#555")
fig.tight_layout(rect=[0,0.045,1,0.96])
save(fig,"fig03_growth_physiology")

# --- fig04 soil & ion panel (author-reported effects) ------------------------
soil=[r for r in REPORTED if r[0].startswith("Soil")]
soil_keys=[]
for r in soil:
    if r[0] not in soil_keys: soil_keys.append(r[0])
ypos=np.arange(len(soil_keys))[::-1]
fig,ax=plt.subplots(figsize=(9,0.55*len(soil_keys)+2.2))
for i,k in enumerate(soil_keys):
    entries=[r for r in soil if r[0]==k and r[1] in ("2% BC","2% BC@Fe")]
    for j,r in enumerate(entries):
        val = (r[3]*100 if r[2]=="fold" else r[3])
        ax.barh(ypos[i]+(j-0.5)*0.28,val,height=0.26,
                color=COLORS[2] if r[1]=="2% BC" else COLORS[4],alpha=0.9)
        ax.text(val+(-3 if val<0 else 3),ypos[i]+(j-0.5)*0.28,
                f"{r[3]:g}{'x' if r[2]=='fold' else (' pH' if r[2]=='absolute' else '%')}",
                va="center",ha="right" if val<0 else "left",fontsize=7.5)
ax.set_yticks(ypos); ax.set_yticklabels(soil_keys,fontsize=9)
ax.axvline(0,color="#333",lw=0.8)
ax.set_xlabel("Author-reported change vs CK (% change, fold as (fold-1)x100, pH in units)")
ax.set_title("Soil salinity, alkalinity and fertility: author-reported effects",fontsize=10)
ax.grid(axis="x",alpha=0.2)
fig.text(0.5,0.015,"Values transcribed verbatim from Results text p.2108-2109 and Tables S3/S4. "
                    "Not digitized; no inferential statistics available.",ha="center",fontsize=7.2,color="#555")
fig.tight_layout(rect=[0,0.05,1,1])
save(fig,"fig04_soil_ions")

# --- fig05 exploratory integration: PCA + Spearman on treatment means --------
pca_keys=["biomass","height","SPAD","NPR","Gs","WUE","leaf_Na","leaf_MDA"]
X=np.array([[ALL[k][0]["mean"][i] for k in pca_keys] for i in range(5)])
Z=(X-X.mean(0))/X.std(0,ddof=1)
U,S,Vt=np.linalg.svd(Z,full_matrices=False)
pc=U[:,:2]*S[:2]
rho,_=spearmanr(Z)
fig=plt.figure(figsize=(11.5,5))
ax1=fig.add_subplot(1,2,1)
ax1.scatter(pc[:,0],pc[:,1],s=90,c=COLORS,edgecolor="#333")
for i,t in enumerate(TRTS):
    ax1.annotate(t,(pc[i,0],pc[i,1]),textcoords="offset points",xytext=(7,5),fontsize=8.5)
ax1.axhline(0,color="#999",lw=0.6); ax1.axvline(0,color="#999",lw=0.6)
ax1.set_xlabel(f"PC1 ({S[0]**2/S.sum()**2*100:.0f}% var)"); ax1.set_ylabel(f"PC2 ({S[1]**2/S.sum()**2*100:.0f}% var)")
ax1.set_title("PCA on treatment means (n=5)")
ax2=fig.add_subplot(1,2,2)
im=ax2.imshow(rho,cmap="RdBu_r",vmin=-1,vmax=1,aspect="auto")
short=["bio","height","SPAD","NPR","Gs","WUE","Na+","MDA"]
ax2.set_xticks(range(len(short)),short,rotation=45,ha="right",fontsize=8)
ax2.set_yticks(range(len(short)),short,fontsize=8)
for i in range(len(short)):
    for j in range(len(short)):
        ax2.text(j,i,f"{rho[i,j]:.1f}",ha="center",va="center",fontsize=7,
                 color="white" if abs(rho[i,j])>0.6 else "#111")
fig.colorbar(im,ax=ax2,fraction=0.046,pad=0.02)
ax2.set_title("Spearman correlation (n=5 treatment means)")
fig.text(0.5,0.015,"EXPLORATORY ONLY: computed on 5 treatment means, not on raw replicates. "
                   "Axis directions are not causal. No random forest / SHAP / SEM claimed.",
         ha="center",fontsize=7.5,color="#a11")
fig.tight_layout(rect=[0,0.05,1,1])
save(fig,"fig05_integration")

# --- fig06 evidence summary: measured vs proposed ---------------------------
fig,ax=plt.subplots(figsize=(10.5,5.4)); ax.axis("off")
ax.set_xlim(0,10.5); ax.set_ylim(0,5.4)
ax.text(0.2,5.1,"Evidence summary: measured results vs proposed mechanisms",fontsize=14,fontweight="bold")
meas=[(" Biomass +288.8% (2% BC@Fe)","Table/Fig 3"),
      (" Leaf Na+ -36.8%, Fe +171.4%","Results text / S2"),
      (" NPR +130.5%, WUE highest","Table 2"),
      (" Soil salt -36.6%, EC -39.0%","Results text / S4"),
      (" SOD/POD/CAT +27/+48/+161%","Fig 4 / Results")]
prop=[(" Fe oxides raise Fe availability","mechanism (proposed)"),
      (" Lower pH / zeta potential aids ion adsorption","material data + inference"),
      (" Beneficial copiotrophs enriched (Proteobacteria)","16S/ITS, not reanalysed"),
      (" Benzoxazinoid / phenylpropanoid metabolites","LC-MS, not reanalysed"),
      (" Microbiome-metabolite coupling -> growth","SEM in paper, not reproduced")]
ax.text(0.4,4.55,"MEASURED / REPORTED",fontsize=10.5,fontweight="bold",color="#1b6b3a")
ax.text(5.5,4.55,"PROPOSED / NOT REPRODUCED",fontsize=10.5,fontweight="bold",color="#a05600")
for i,(t,s) in enumerate(meas):
    y=4.1-i*0.62
    ax.add_patch(FancyBboxPatch((0.4,y-0.2),4.6,0.48,boxstyle="round,pad=0.06",fc="#e8f4ec",ec="#7fb58f"))
    ax.text(0.6,y,t,fontsize=9); ax.text(0.6,y-0.16,s,fontsize=7,color="#555")
for i,(t,s) in enumerate(prop):
    y=4.1-i*0.62
    ax.add_patch(FancyBboxPatch((5.5,y-0.2),4.6,0.48,boxstyle="round,pad=0.06",fc="#fdf1e0",ec="#d9a86b"))
    ax.text(5.7,y,t,fontsize=9); ax.text(5.7,y-0.16,s,fontsize=7,color="#765")
ax.text(0.4,0.5,"Rule applied: arrows are not drawn as causal effects. Microbiome/metabolome claims are "
                 "limited to what the paper reported; raw feature tables were not available for reanalysis.",
        fontsize=7.8,color="#444")
save(fig,"fig06_evidence_summary")

print("DONE. Files written under",ROOT)
print("summary rows:",len(summary),"effect rows:",len(eff))
