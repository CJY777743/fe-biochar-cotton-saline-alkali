# Iron-modified biochar alleviates salt-alkali stress in cotton: a reproducibility-oriented analysis

## Research question

Does iron-modified biochar (BC@Fe) improve cotton performance under saline-alkali stress relative to an untreated control (CK) and to unmodified biochar (BC), and through which measured layers (soil chemistry → iron/ion homeostasis → physiology → biomass)?

**Design.** Pot experiment, 100 days, cotton cultivar Huamian 702, saline-alkali soil from Xinjiang; five treatments (CK, 1% BC, 2% BC, 1% BC@Fe, 2% BC@Fe), n = 3 pots per treatment. There is **no Fe-only control**, so any iron-specific contribution is described as an association with the BC@Fe treatment, not as proven synergy. Fresh biomass after a pot experiment is reported as **biomass, not lint or seed-cotton yield**.

## Data provenance (explicit, per the SKILL)

Source: Wang J, Riaz M, Babar S, Wang X, Xia X, Yan B, Jiang C. *Iron-modified biochar alleviates salt-alkali stress in cotton by enhancing iron availability and rhizosphere microbiome metabolite interactions.* Plant and Soil 516, 2101–2120 (2025). doi:10.1007/s11104-025-07854-0. The paper states "Data will be made available on request": **no raw replicate-level dataset is publicly available**.

| Provenance type | What it is | How it is used |
|---|---|---|
| `author_summary` | Exact mean ± SD, n = 3 from Table 1 (material) and Table 2 (photosynthesis) | Primary quantitative comparisons; Hedges' g with 95% CI where SD and n exist |
| `author_report` | Percent/fold changes stated verbatim in the Results text and Tables S2–S4 | Descriptive effect reporting; never converted into p values |
| `digitized` | Bar heights read from Figures 3 and 4; SD approximated from published error bars | Descriptive visualization only; **no inferential statistics** from digitized values |

Digitized values are never presented as raw observations. No simulated values were created. Microbiome/metabolome feature tables were not available, so those layers are reported only as described by the authors and are **not reanalyzed**.

## Analysis methods

1. Validate treatment coding, units, group sizes, provenance. `2% BC` and `2% BC@Fe` kept separate throughout; CK is explicit with a valid mean and n.
2. Summarize each endpoint by treatment (mean, SD, n, author significance letters).
3. CK-centred absolute and percentage changes; Hedges' g with 95% CI for endpoints with published mean/SD/n = 3.
4. Descriptive comparisons for author-reported and digitized values; **no p values invented** from error bars. Duncan-test letters from the paper are transcribed, not recomputed.
5. Contrasts kept distinct: CK vs each treatment (efficacy), `2% BC` vs `2% BC@Fe` (modification association), 1% vs 2% within material type (dose).
6. Exploratory standardized PCA and Spearman correlation on **treatment means (n = 5)** only — explicitly not causal, not primary evidence. No random forest / SHAP / SEM claimed as reproduction.

## Core results

- **Growth:** under 2% BC@Fe, total fresh biomass increased by 288.8% (3.9× CK) vs 3.0× under 2% BC; plant height +116.7%, root length +104.7% (author-reported, Results p. 2107).
- **Photosynthesis (Table 2, exact):** net photosynthetic rate rose from 3.17 ± 0.93 (CK) to 7.30 ± 0.36 μmol m⁻² s⁻¹ under 2% BC@Fe (+130.3% computed, Hedges' g = 3.35); water-use efficiency 1.22 ± 0.11 → 2.03 ± 0.06 (g = 5.22). Stomatal conductance and transpiration also increased.
- **Ion homeostasis:** leaf Na⁺ decreased 36.8% under 2% BC@Fe vs 19.9% under 2% BC; leaf Fe increased 171.4%; K⁺/Na⁺, Ca²⁺/Na⁺ and Mg²⁺/Na⁺ ratios rose 2.8-, 11.4- and 3.2-fold (author-reported).
- **Antioxidants:** SOD, POD, CAT activities increased 27.2%, 48.3% and 161.4% under 2% BC@Fe; leaf/root MDA decreased (Results p. 2107, Fig. 4).
- **Soil:** 2% BC@Fe reduced water-soluble Na⁺ 40.6%, HCO₃⁻ 30.5%, total salt 36.6%, exchangeable Na⁺ 18.6%, EC 39.0% and pH by 0.40 units; effects consistently larger than 2% BC (Results p. 2108–2109, Tables S3/S4).
- **Material basis (Table 1):** available Fe 2.24 → 691.10 mg kg⁻¹, specific surface area 30.36 → 48.59 m² g⁻¹, pH 9.60 → 4.69 from BC to BC@Fe.

## Interpretation and limits

Direction of evidence: soil chemistry and Fe availability → ion homeostasis and antioxidant defense → photosynthesis → biomass. This ordering is a synthesis of measured endpoints, **not a causal path identified by this analysis**. Because there is no Fe-only control and no raw replicate data, the iron-specific mechanism remains an association. PCA/correlation on five treatment means are exploratory only. All results are pot-scale biomass, not field yield.

## Files

- `skills/fe-biochar-cotton-saline-alkali/SKILL.md` and `references/data-schema.md` — the reusable workflow (unchanged).
- `scripts/analyze.py` — the workflow invocation that regenerates all outputs.
- `data/processed/analysis_ready.csv`, `data_dictionary.csv` — summary-level analysis table and units/directions.
- `outputs/tables/summary.csv`, `effect_sizes.csv`, `statistical_tests.csv`, `reported_effects.csv`.
- `outputs/figures/fig01…fig06` — editable SVG + 300 dpi PNG.
- `index.html` — GitHub Pages report with interactive treatment/endpoint filtering; numbers are embedded unchanged from the tables.

## Reproducibility

```bash
pip install numpy pandas matplotlib scipy
python scripts/analyze.py
```
