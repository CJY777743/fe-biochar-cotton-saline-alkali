---
name: fe-biochar-cotton-saline-alkali
description: Analyze and visualize iron-modified biochar effects on cotton growth, physiology, ion homeostasis, and saline-alkali soil properties. Use for pot or field data comparing BC, BC@Fe, rates, and controls; do not use for unrelated cotton or biochar datasets.
---

# Iron-modified biochar and cotton saline-alkali stress

Produce a reproducible analysis that tests whether iron-modified biochar (BC@Fe) improves cotton performance under saline-alkali stress relative to untreated controls and unmodified biochar (BC). Organize the evidence as soil chemistry -> iron and ion homeostasis -> physiology -> biomass or yield.

## Inputs and provenance

Read [references/data-schema.md](references/data-schema.md) before inspecting or transforming a dataset.

Require each observation or summary value to have a source and unit. Distinguish raw replicate-level data, author-provided summaries, values digitized from a published figure or table, and simulated values. Never present digitized or simulated data as raw observations.

Identify:

- treatment groups, including CK, BC, BC@Fe, application rate, and any Fe-only control;
- salinity or alkalinity level, soil origin, cultivar, duration, and experimental unit;
- replicate count and whether multiple plants within a pot are true replicates;
- measured endpoints, units, and whether higher or lower values are beneficial;
- availability of raw microbiome or metabolome feature tables. Do not reanalyze abundance tables if only summary means are available.

If the comparison lacks an Fe-only control, describe the contribution of iron modification as an association with the BC@Fe treatment, not proof of a synergistic iron effect. Do not call fresh biomass cotton yield. The source paper measured biomass after a 100-day pot experiment, not lint or seed-cotton yield.

## Analysis workflow

1. Validate treatment coding, units, group sizes, missing values, and replicate structure. Flag implausible or undocumented values without silently deleting them.
2. Summarize each endpoint by treatment as mean, SD, n, and minimum/maximum. Use median and IQR when distributions are strongly skewed.
3. Calculate the difference from CK for every endpoint. Report absolute change, percentage change when the CK mean is safely nonzero, and Hedges' g when replicate-level data and SD are available.
4. For replicate-level data, use a one-way model with treatment as the factor. Use Dunnett contrasts against CK when the scientific question is control comparison; use Tukey or Games-Howell for all-pair comparisons. Report effect sizes, 95% confidence intervals, exact n, and multiplicity-adjusted p values.
5. For summary-only or digitized data, perform descriptive comparisons and effect-size visualization. Do not invent a p value from combined mean and error bars without documenting the approximation.
6. Compare `2% BC` with `2% BC@Fe` to isolate the modification contrast, CK with each treatment to estimate overall efficacy, and 1% with 2% within material type to assess dose. Keep these contrasts visibly distinct.
7. When replicate-level data cover multiple soil, physiological, and growth endpoints, use standardized PCA and Spearman correlation as exploratory integration. State the number of complete observations and do not interpret axis directions as causal mechanisms.
8. Treat random forest, SHAP, or structural equation modeling as optional exploratory analyses. With approximately 15 pot observations, do not use them as the primary evidence or claim stable variable importance.

For stress indicators such as Na+, MDA, pH, EC, and total salt, lower values are usually beneficial; for biomass, photosynthesis, available Fe, and K+/Na+, higher values are usually beneficial. Store this direction as endpoint metadata and use it only to orient the effect heatmap. Do not multiply all stress indicators by negative one in the underlying data.

## Required figures

Produce a coherent sequence rather than one oversized multi-panel figure:

1. Treatment and evidence-flow diagram showing CK, BC, BC@Fe, rates, and the layered endpoints.
2. Effect-size heatmap with endpoints as rows, treatments as columns, CK-centered values, explicit favorable/unfavorable direction, and units in the row labels.
3. Growth and physiology panel containing biomass, height, root length, SPAD, net photosynthetic rate, and water-use efficiency when available. Show mean +/- SD and overlay raw replicate points when available.
4. Soil and ion-homeostasis panel containing pH, EC, total salt, Na+, HCO3-, available Fe, and selected K+/Na+, Ca2+/Na+, or Mg2+/Na+ ratios when available.
5. Exploratory integration panel with PCA scores and a Spearman correlation matrix, limited to endpoints with adequate complete observations.
6. Evidence summary figure that distinguishes measured results from proposed mechanisms. Do not draw arrows as causal effects unless a justified model supports them.

Use colorblind-safe categorical colors, keep scale limits identical when panels share a unit, export editable SVG plus 300 dpi PNG, label panels consistently, and include n and the statistical test in captions. Avoid 3D plots and charts without units.

## Quality gates

Before reporting results, verify:

- CK is explicit and has a valid mean and replicate count;
- 1% and 2% application rates have not been mixed;
- BC and BC@Fe are never merged;
- replicate-level and literature-derived values are kept in separate provenance columns;
- percentage change is omitted or explicitly rejected when the CK mean is zero or near zero;
- significance letters or p values match the test actually performed;
- biomass is not renamed yield, and no treatment-level correlation is described as causal;
- microbiome and metabolome claims are limited to the data actually analyzed.

## Outputs

Write a self-contained analysis with this structure:

```text
data/processed/analysis_ready.csv
outputs/tables/summary.csv
outputs/tables/effect_sizes.csv
outputs/tables/statistical_tests.csv
outputs/figures/fig01_evidence_flow.svg
outputs/figures/fig02_effect_heatmap.svg
outputs/figures/fig03_growth_physiology.svg
outputs/figures/fig04_soil_ions.svg
outputs/figures/fig05_integration.svg
outputs/report.md
```

The report must include the research question, data provenance, treatment design, analysis methods, sample sizes, core results, limitations, and reproducibility instructions. If a GitHub Pages site is requested, adapt the report into a concise narrative and expose at least one interactive treatment or endpoint filter without changing the underlying numerical results.

