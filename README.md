# Fe-modified biochar × cotton saline-alkali stress — AI4S analysis

This repository packages a reusable analysis workflow (SKILL) and its invocation
for an AI-for-Science homework: **establish a reusable SKILL, invoke it to complete
a real data-analysis/visualization task, and publish the results on GitHub Pages.**

## Alignment with homework requirements

| # | Requirement | Where it is satisfied |
|---|---|---|
| 1 | 确定真实科研需求（复现已发表论文的核心图表/统计结论） | 复现 Wang et al. 2025 *Plant and Soil*；见 "Scientific question" 与 `outputs/report.md` |
| 2 | 自建 SKILL（目标 / 输入规范 / 分析步骤 / 质检 / 输出格式） | `skills/fe-biochar-cotton-saline-alkali/SKILL.md` + `references/data-schema.md` |
| 3 | 调用 SKILL 完成分析，并保留 SKILL 定义、分析代码、示例数据或调用记录 | SKILL 定义见上；代码 `scripts/analyze.py` + `scripts/build_site.py`；示例数据 `data/raw/*.csv`；调用记录 `WORKFLOW_LOG.md` |
| 4 | 发布到 GitHub Pages，可在线浏览与交互查看 | https://cjy777743.github.io/fe-biochar-cotton-saline-alkali/ (`index.html` 含指标/处理交互筛选器) |

中文说明另见 `SKILL与项目说明.md`；本次调用的逐步记录见 `WORKFLOW_LOG.md`。

## Scientific question

Does iron-modified biochar (BC@Fe) alleviate saline-alkali stress in cotton more
effectively than pristine biochar (BC)? Evidence is organized as
soil chemistry → iron/ion homeostasis → physiology → biomass.

Source paper: Wang J, Riaz M, Babar S, Wang X, Xia X, Yan B, Jiang C.
*Iron-modified biochar alleviates salt-alkali stress in cotton by enhancing iron
availability and rhizosphere microbiome metabolite interactions.*
**Plant and Soil** 516, 2101–2120 (2025). doi:10.1007/s11104-025-07854-0.

## Repository contents

```text
skills/fe-biochar-cotton-saline-alkali/
├── SKILL.md                      # reusable workflow definition (task 2)
└── references/data-schema.md     # input data specification
scripts/
├── analyze.py                    # workflow invocation: tables + figures (task 3)
└── build_site.py                 # build the interactive report page (task 3)
data/processed/
├── analysis_ready.csv            # summary-level analysis table
└── data_dictionary.csv           # units, directions, provenance
outputs/
├── report.md                     # full analysis report
├── tables/                       # summary, effect sizes, tests, reported effects
└── figures/                      # fig01–fig06, editable SVG + 300 dpi PNG
index.html                        # GitHub Pages entry (task 4)
assets/                           # figures used by the webpage
```

## Data & provenance

The paper states "Data will be made available on request", so raw replicate-level
data are not public. This analysis therefore uses, with explicit labels:

- `author_summary` — exact mean ± SD, n = 3 (Table 1 material properties; Table 2 photosynthesis);
- `author_report` — percentage/fold effects stated in Results and Tables S2–S4;
- `digitized` — bar heights read from Figures 3–4 (descriptive only, no inferential statistics).

No p values are invented from error bars, no simulated values are created, and
digitized data are never presented as raw observations. Fresh biomass is reported
as biomass, not cotton yield; without an Fe-only control the iron effect is an
association, not proven synergy.

## Reproduce

```bash
pip install numpy pandas matplotlib scipy
python scripts/analyze.py
python scripts/build_site.py
bash scripts/upload.sh     # optional: push outputs to this repository
```

## Results at a glance

Under 2% BC@Fe vs CK: total fresh biomass +288.8%, net photosynthetic rate
+130.3% (Hedges' g = 3.35), leaf Na⁺ −36.8%, soil total salt −36.6%, soil EC
−39.0%. Full details and limitations are in `outputs/report.md` and the
interactive site.

**Live site:** https://cjy777743.github.io/fe-biochar-cotton-saline-alkali/
