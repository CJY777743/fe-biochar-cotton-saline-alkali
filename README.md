# Fe-modified biochar cotton saline-alkali analysis

This repository package contains a reusable Codex skill for analyzing the effects of iron-modified biochar on cotton under saline-alkali stress.

## Contents

```text
skills/fe-biochar-cotton-saline-alkali/
|-- SKILL.md
`-- references/
    `-- data-schema.md
```

## Scientific scope

The workflow is based on the experimental design and reported endpoints in:

Wang J, Riaz M, Babar S, Wang X, Xia X, Yan B, Jiang C. Iron-modified biochar alleviates salt-alkali stress in cotton by enhancing iron availability and rhizosphere microbiome-metabolite interactions. *Plant and Soil* 516, 2101-2120 (2025). https://doi.org/10.1007/s11104-025-07854-0

The paper reports a pot experiment with CK, 1% BC, 2% BC, 1% BC@Fe, and 2% BC@Fe treatments, three replicates per treatment, and cotton cultivar Huamian 702. The published data are available on request rather than as an open raw dataset. Any literature-derived or digitized values must be labeled accordingly.

## How to use

Place the skill folder under `skills/` in the project repository. Provide the skill with either:

1. replicate-level experimental data in tidy CSV/XLSX format; or
2. a clearly documented summary table containing mean, SD, and n values.

The skill will define the analysis, quality checks, figures, and output structure. It must not infer yield from fresh biomass or treat correlation as proof of causation.

