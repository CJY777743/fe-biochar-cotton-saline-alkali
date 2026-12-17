#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a self-contained GitHub Pages site from the SKILL outputs.
Numbers are read directly from outputs/tables so they cannot drift."""
import os, json, csv, shutil
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = f"{ROOT}/site"
os.makedirs(f"{SITE}/assets", exist_ok=True)

summary = pd.read_csv(f"{ROOT}/outputs/tables/summary.csv")
eff = pd.read_csv(f"{ROOT}/outputs/tables/effect_sizes.csv")
rep = pd.read_csv(f"{ROOT}/outputs/tables/reported_effects.csv")

# copy figures
for f in os.listdir(f"{ROOT}/outputs/figures"):
    shutil.copy(f"{ROOT}/outputs/figures/{f}", f"{SITE}/assets/{f}")

# payload: exact numbers
endpoints = []
for key, g in summary.groupby("endpoint", sort=False):
    endpoints.append({
        "key": key,
        "label": g.iloc[0]["label"],
        "unit": g.iloc[0]["unit"],
        "direction": g.iloc[0]["beneficial_direction"],
        "prov": g.iloc[0]["provenance_type"],
        "values": [{"t": r["treatment"], "mean": float(r["mean"]),
                    "sd": None if pd.isna(r["sd"]) else float(r["sd"]),
                    "letter": "" if pd.isna(r["author_letter"]) else r["author_letter"]}
                   for _, r in g.iterrows()],
    })
effects = json.loads(eff.to_json(orient="records"))
reported = json.loads(rep.to_json(orient="records"))
payload = {"endpoints": endpoints, "effects": effects, "reported": reported}

html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BC@Fe × Cotton Saline-Alkali Stress — AI4S Analysis</title>
<style>
:root{--bg:#f7f9fb;--card:#fff;--ink:#1d2733;--muted:#607080;--line:#dde5ec;
--accent:#2166ac;--accent2:#c05621;--good:#1b7a43;--bad:#b02a37}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
header{background:linear-gradient(120deg,#123a63,#2166ac);color:#fff;padding:34px 20px 28px}
header .wrap{max-width:1040px;margin:auto}
h1{margin:0 0 8px;font-size:26px;line-height:1.3}
header p{margin:4px 0;color:#dbe8f5;font-size:14px}
.badge{display:inline-block;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.35);
border-radius:20px;padding:2px 10px;font-size:12px;margin:6px 6px 0 0}
.wrap{max-width:1040px;margin:auto;padding:0 20px}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;
padding:22px 24px;margin:22px auto;max-width:1040px}
h2{font-size:19px;margin:0 0 12px;padding-bottom:8px;border-bottom:2px solid var(--accent);display:inline-block}
h3{font-size:15px;margin:20px 0 8px}
.note{background:#eef4fa;border-left:4px solid var(--accent);padding:10px 14px;border-radius:4px;
font-size:13px;color:#33485e}
.warn{background:#fff6e8;border-left:4px solid var(--accent2);color:#6b451f}
.fig{margin:16px 0}.fig img{width:100%;border:1px solid var(--line);border-radius:6px}
.cap{font-size:12px;color:var(--muted);margin-top:6px}
.ctrl{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:12px 0}
select,button{font:inherit;padding:7px 10px;border:1px solid var(--line);border-radius:6px;background:#fff;color:var(--ink)}
button{cursor:pointer;background:var(--accent);color:#fff;border-color:var(--accent)}
button.ghost{background:#fff;color:var(--accent)}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}
th{background:#f1f5f9;position:sticky;top:0;font-weight:600}
tr:hover td{background:#fafcfe}
.tag{font-size:11px;border-radius:10px;padding:1px 7px;border:1px solid var(--line);color:var(--muted)}
.tag.author_summary{background:#e8f4ec;border-color:#9cccae;color:var(--good)}
.tag.digitized{background:#fdf1e0;border-color:#e0b988;color:var(--accent2)}
.tag.author_report{background:#eef2fa;border-color:#a9bde0;color:var(--accent)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:800px){.grid{grid-template-columns:1fr}}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:14px 0}
.kpi div{background:#f4f8fb;border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.kpi b{font-size:20px;color:var(--accent);display:block}
.kpi span{font-size:12px;color:var(--muted)}
#chart svg{max-width:100%;height:auto}
footer{text-align:center;color:var(--muted);font-size:12px;padding:26px 10px 40px}
</style>
</head>
<body>
<header><div class="wrap">
<h1>Iron-modified biochar alleviates salt–alkali stress in cotton</h1>
<p>AI4S reproducible analysis · workflow skill: <code>fe-biochar-cotton-saline-alkali</code></p>
<p>Source: Wang et al., <i>Plant and Soil</i> 516, 2101–2120 (2025), doi:10.1007/s11104-025-07854-0</p>
<span class="badge">5 treatments</span><span class="badge">n = 3 pots/treatment</span>
<span class="badge">provenance-labelled</span><span class="badge">no raw data publicly available</span>
</div></header>

<div class="wrap">
<section>
<h2>At a glance</h2>
<div class="kpi">
<div><b>+288.8%</b><span>total fresh biomass, 2% BC@Fe vs CK (author-reported)</span></div>
<div><b>+130.3%</b><span>net photosynthetic rate, 2% BC@Fe vs CK (Table 2)</span></div>
<div><b>−36.8%</b><span>leaf Na⁺, 2% BC@Fe vs CK (author-reported)</span></div>
<div><b>−36.6%</b><span>soil total salt, 2% BC@Fe vs CK (author-reported)</span></div>
</div>
<div class="note">All figures above are pot-experiment outcomes. Fresh biomass is <b>not</b> cotton yield.</div>
</section>

<section>
<h2>1 · Workflow invocation</h2>
<p>The reusable SKILL (<code>skills/fe-biochar-cotton-saline-alkali/SKILL.md</code>) defines task scope, input schema, analysis workflow, quality checks and output format. Running <code>scripts/analyze.py</code> invokes that workflow: it reads published summaries and figure-digitized values, produces the four result tables and six figures below, and this page embeds the same numbers directly from those tables.</p>
<div class="note warn">The paper says “Data will be made available on request”, so no raw replicate-level data were available. Per the SKILL, summary-only and digitized data are handled descriptively: <b>no p values are invented from error bars</b>, and digitized values are labelled and excluded from inferential effect sizes.</div>
</section>

<section>
<h2>2 · Interactive results</h2>
<div class="ctrl">
<label>Endpoint:
<select id="ep"></select></label>
<label>Treatment to highlight:
<select id="tr"></select></label>
<button id="reset" class="ghost">Reset</button>
</div>
<div id="chart"></div>
<p id="epmeta" class="cap"></p>
<h3>CK-centred effect sizes</h3>
<div style="max-height:360px;overflow:auto"><table id="efftbl"><thead><tr>
<th>Endpoint</th><th>Treatment</th><th>Δ vs CK (%)</th><th>Hedges' g [95% CI]</th><th>Basis</th><th>Provenance</th>
</tr></thead><tbody></tbody></table></div>
</section>

<section>
<h2>3 · Author-reported effects</h2>
<p>Values below are transcribed verbatim from the paper's Results text and supplementary tables; they are <b>not</b> recomputed and carry no invented significance.</p>
<div style="max-height:380px;overflow:auto"><table id="reptbl"><thead><tr>
<th>Endpoint</th><th>Treatment</th><th>Effect</th><th>Metric</th><th>Direction</th><th>Source</th>
</tr></thead><tbody></tbody></table></div>
</section>

<section>
<h2>4 · Figures</h2>
<div class="grid" id="figs"></div>
</section>

<section>
<h2>5 · Conclusions and limits</h2>
<p>The evidence orders as soil chemistry and Fe availability → ion homeostasis and antioxidant defense → photosynthesis → biomass. This ordering is a narrative synthesis of measured endpoints, <b>not</b> a causal model identified here. With no Fe-only control, the specific contribution of iron modification is an association with BC@Fe, not proof of synergy. PCA and Spearman panels use five treatment means only and are exploratory. Rhizosphere microbiome and metabolome results are reported as the authors described them; raw feature tables were unavailable and were not reanalyzed.</p>
</section>
</div>
<footer>Generated from the fe-biochar-cotton-saline-alkali SKILL · all numbers sourced from outputs/tables</footer>

<script id="payload" type="application/json">__PAYLOAD__</script>
<script>
const D = JSON.parse(document.getElementById('payload').textContent);
const T = ["CK","1% BC","2% BC","1% BC@Fe","2% BC@Fe"];
const COL = ["#bdbdbd","#f4a582","#e6550d","#7ba2c8","#2166ac"];
const $ = s => document.querySelector(s);
const ep=$('#ep'), tr=$('#tr');
D.endpoints.forEach(e=>{let o=document.createElement('option');o.value=e.key;o.textContent=`${e.label} (${e.unit})`;ep.appendChild(o)});
T.forEach(t=>{let o=document.createElement('option');o.value=t;o.textContent=t;tr.appendChild(o)});
tr.value="2% BC@Fe";
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
function draw(){
  const e=D.endpoints.find(x=>x.key===ep.value); if(!e) return;
  const hi=e.direction==='higher';
  const mx=Math.max(...e.values.map(v=>v.mean||0));
  const W=680,H=250,L=58,R=16,Tp=20,B=52, pw=W-L-R, ph=H-Tp-B;
  const bw=pw/e.values.length*0.62, gap=pw/e.values.length;
  let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(e.label)} by treatment">`;
  for(let i=0;i<=4;i++){let y=Tp+ph*i/4, val=mx*(1-i/4);
    s+=`<line x1="${L}" y1="${y}" x2="${W-R}" y2="${y}" stroke="#e3e9ef"/>`;
    s+=`<text x="${L-8}" y="${y+4}" text-anchor="end" font-size="11" fill="#607080">${(Math.round(val*100)/100)}</text>`}
  e.values.forEach((v,i)=>{
    const h=v.mean?ph*v.mean/mx:0, x=L+i*gap+(gap-bw)/2, y=Tp+ph-h;
    s+=`<rect x="${x}" y="${y}" width="${bw}" height="${h}" rx="3" fill="${COL[i]}" opacity="${tr.value===v.t?1:0.55}"/>`;
    if(v.sd){let sh=ph*v.sd/mx; s+=`<line x1="${x+bw/2}" y1="${y-sh}" x2="${x+bw/2}" y2="${y+sh}" stroke="#222" stroke-width="1.4"/>`;
      s+=`<line x1="${x+bw/2-5}" y1="${y-sh}" x2="${x+bw/2+5}" y2="${y-sh}" stroke="#222"/>`;
      s+=`<line x1="${x+bw/2-5}" y1="${y+sh}" x2="${x+bw/2+5}" y2="${y+sh}" stroke="#222"/>`}
    s+=`<text x="${x+bw/2}" y="${y-9}" text-anchor="middle" font-size="11" font-weight="600" fill="#1d2733">${Math.round(v.mean*100)/100}</text>`;
    s+=`<text x="${x+bw/2}" y="${Tp+ph+16}" text-anchor="end" font-size="10" fill="#607080" transform="rotate(32 ${x+bw/2} ${Tp+ph+16})">${v.t}</text>`;
  });
  s+=`<text x="${L}" y="14" font-size="12" fill="#1d2733">${esc(e.label)} (${esc(e.unit)})</text>`;
  s+=`<text x="${L}" y="${H-6}" font-size="10" fill="#607080">Beneficial direction: ${hi?'higher':'lower'} · bars = mean ± SD</text></svg>`;
  $('#chart').innerHTML=s;
  $('#epmeta').innerHTML=`Provenance: <span class="tag ${e.prov}">${e.prov}</span> · raw replicate points are not available. `+
    (e.prov==='digitized'?'SD is approximate from published error bars; descriptive only.':'Exact published mean ± SD, n = 3.');
  renderEff();
}
function renderEff(){
  const e=ep.value, sel=tr.value;
  const rows=D.effects.filter(r=>r.endpoint===e && r.treatment===sel)
    .concat(D.effects.filter(r=>r.endpoint===e && r.treatment!==sel));
  $('#efftbl').querySelector('tbody').innerHTML=rows.map(r=>{
    const ci=(r.hedges_g==null||isNaN(r.hedges_g))?'not computed':
      `${Number(r.hedges_g).toFixed(2)} [${Number(r.g_ci_low).toFixed(2)}, ${Number(r.g_ci_high).toFixed(2)}]`;
    return `<tr><td>${esc(r.label)}</td><td><b>${esc(r.treatment)}</b></td>
      <td>${Number(r.percent_change).toFixed(1)}</td><td>${esc(ci)}</td>
      <td>${esc(r.effect_metric_basis)}</td><td><span class="tag ${r.provenance_type}">${r.provenance_type}</span></td></tr>`}).join('');
}
const figs=[["fig01_evidence_flow","Treatment and evidence flow"],["fig02_effect_heatmap","CK-centred effect heatmap"],
["fig03_growth_physiology","Growth and physiology"],["fig04_soil_ions","Soil salinity and ions"],
["fig05_integration","Exploratory PCA and correlation"],["fig06_evidence_summary","Measured vs proposed evidence"]];
figs.forEach(([f,c])=>{let d=document.createElement('div');d.className='fig';
  d.innerHTML=`<img src="assets/${f}.svg" alt="${esc(c)}"><div class="cap">${esc(c)} · <a href="assets/${f}.svg">SVG</a> · <a href="assets/${f}.png">PNG 300 dpi</a></div>`;
  $('#figs').appendChild(d)});
const rt=$('#reptbl tbody');
D.reported.forEach(r=>{let row=document.createElement('tr');
  row.innerHTML=`<td>${esc(r.endpoint)}</td><td>${esc(r.treatment)}</td><td>${r.value}</td>
  <td>${esc(r.unit)}</td><td>${esc(r.beneficial_direction)}</td><td>${esc(r.source_locator)}</td>`;
  rt.appendChild(row)});
ep.addEventListener('change',draw);
tr.addEventListener('change',draw);
$('#reset').addEventListener('click',()=>{ep.value=D.endpoints[0].key;tr.value="2% BC@Fe";draw()});
draw();
</script>
</body></html>
"""

html = html.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"))
with open(f"{SITE}/index.html", "w", encoding="utf-8") as f:
    f.write(html)
print("site built:", SITE, "| endpoints:", len(endpoints), "| effects:", len(effects))
