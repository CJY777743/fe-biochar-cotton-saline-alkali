# Data schema and validation rules

Use a tidy table with one row per experimental unit when replicate-level data are available. Keep one column per measured variable and store units in a separate data dictionary.

## Required design columns

| Column | Meaning | Example |
|---|---|---|
| `sample_id` | Unique experimental unit | `P01` |
| `experiment_id` | Study or batch identifier | `pot_2025` |
| `treatment` | Explicit treatment label | `2% BC@Fe` |
| `material` | `none`, `BC`, or `BC@Fe` | `BC@Fe` |
| `rate_pct` | Application rate as percent dry soil mass | `2` |
| `salinity_level` | Stress level or measured baseline | `saline_alkali` |
| `replicate` | True experimental replicate | `1` |
| `block` | Block or greenhouse position when applicable | `B1` |
| `cultivar` | Cotton cultivar | `Huamian 702` |
| `duration_days` | Treatment duration | `100` |
| `data_source` | Citation, table, figure, or raw-data label | `Table 2` |
| `provenance_type` | `raw`, `author_summary`, `digitized`, or `simulated` | `author_summary` |

## Common response columns

Add only columns that exist in the source data. Record the unit and beneficial direction for each response in a separate data dictionary.

### Growth and physiology

- `fresh_biomass_g`
- `dry_biomass_g`
- `plant_height_cm`
- `root_length_cm`
- `spad`
- `net_photosynthetic_rate`
- `intercellular_co2`
- `stomatal_conductance`
- `transpiration_rate`
- `water_use_efficiency`

### Antioxidant and stress physiology

- `sod_activity`
- `pod_activity`
- `cat_activity`
- `mda_content`
- `proline_content`

### Plant ions

- `leaf_na`
- `leaf_k`
- `leaf_fe`
- `root_na`
- `k_na_ratio`
- `ca_na_ratio`
- `mg_na_ratio`

### Soil chemistry

- `soil_ph`
- `soil_ec`
- `total_salt`
- `water_soluble_na`
- `water_soluble_k`
- `water_soluble_ca`
- `water_soluble_mg`
- `bicarbonate`
- `carbonate`
- `sulfate`
- `chloride`
- `organic_matter`
- `ammonium_n`
- `available_p`
- `available_k`
- `available_fe`
- `exchangeable_na`

### Optional microbiome and metabolome

Keep feature tables separate from the design table. Required metadata include sample ID, compartment, sequencing or extraction batch, library size or normalization method, and taxonomic or metabolite identifier. Do not append thousands of feature columns to the design table.

## Data dictionary

Create `data/processed/data_dictionary.csv` with:

| Column | Meaning |
|---|---|
| `variable` | Machine-readable column name |
| `label` | Human-readable label |
| `unit` | Physical unit |
| `beneficial_direction` | `higher`, `lower`, or `context_dependent` |
| `method` | Measurement method |
| `source` | Table, figure, supplement, or author-provided file |

## Summary-only data

When only published summaries are available, use a separate table with one row per treatment and endpoint:

| Column | Meaning |
|---|---|
| `treatment` | Treatment label |
| `endpoint` | Variable name |
| `mean` | Published mean |
| `sd` | Published SD when available |
| `n` | Published replicate count |
| `unit` | Physical unit |
| `source_locator` | Exact table, figure panel, or page |
| `provenance_type` | Usually `author_summary` or `digitized` |

Do not mix these rows with raw replicate-level observations without a provenance flag and a clear analysis boundary.

## Validation checks

- Treatment labels must map consistently to material and rate.
- `2% BC` and `2% BC@Fe` must remain separate.
- Replicate IDs must be unique within treatment and experiment.
- Units must be convertible to one canonical unit per endpoint.
- SD and SE must not be confused; transform only when the original definition is known.
- Error-bar values digitized from a figure must record whether they represent SD, SE, or CI.
- Means and n must be positive where required.
- Missing values must not be silently replaced with zero.
- Multiple plants in one pot are not replicates unless the design explicitly defines them as such.
