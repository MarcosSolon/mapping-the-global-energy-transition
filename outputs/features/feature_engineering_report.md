# Feature Engineering Report

Generated at: 2026-06-27T19:58:56+00:00

## Scope

This milestone transforms the validated master dataset into a clustering-ready anchor-year dataset. It does not rebuild ETL, download data, impute values, scale variables, normalize variables, reduce dimensionality, or perform clustering.

## Input

- Source dataset: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/processed/master_dataset.parquet`
- Analytical anchor year: 2023
- Historical baseline for growth features: 2018

## Output

- Clustering CSV: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/processed/clustering_dataset.csv`
- Clustering Parquet: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/processed/clustering_dataset.parquet`

## Feature Engineering Summary

- Candidate features evaluated: 48
- Engineered candidate features: 25
- Selected clustering features: 17
- Excluded features: 31

## Methodological Rationale

The feature engineering strategy is designed to compare countries and economies of very different sizes. Raw totals such as total GDP, total population, total renewable capacity and total electricity generation are excluded from the clustering feature matrix because they primarily measure country scale. They remain useful for reporting context, but they would distort unsupervised distance calculations.

Selected features are organized around six analytical concepts: transition readiness, economic context, renewable infrastructure intensity, renewable technology mix, energy demand/security and emissions intensity. This structure keeps the clustering model interpretable for business users while preserving enough dimensions to distinguish different transition profiles.

Percentage features are retained in 0-100 form at this stage. They are not manually transformed before clustering because scaling is handled explicitly in the modeling stage. Per-capita and per-GDP features are retained in natural units for auditability and later standardized before distance-based modeling.

## Selected Features

| feature_name | category | unit | missing_pct | coverage_pct | business_rationale |
| --- | --- | --- | --- | --- | --- |
| access_to_electricity_pct | Development context | percent, 0-100 | 0.9217 | 99.0783 | Separates countries with basic energy access gaps from countries already operating mature electricity systems. |
| gdp_per_capita_constant_2015_usd | Economic context | constant 2015 USD/person | 6.9124 | 93.0876 | Controls for national income level without allowing total GDP to dominate the clustering. |
| renewable_capacity_per_million_people_mw | Renewable scale intensity | MW per million people | 6.9124 | 93.0876 | Measures how much renewable infrastructure exists relative to the size of the population served. |
| renewable_capacity_per_billion_gdp_mw | Renewable economic intensity | MW per billion constant 2015 USD | 11.5207 | 88.4793 | Highlights renewable infrastructure depth relative to economic scale. |
| renewable_generation_per_capita_kwh | Renewable output intensity | kWh/person/year | 5.9908 | 94.0092 | Distinguishes countries where renewable assets translate into meaningful renewable electricity output. |
| renewable_electricity_share_pct | Electricity transition | percent | 14.2857 | 85.7143 | Directly measures the renewable share of national electricity supply. |
| solar_share_of_renewable_capacity_pct | Technology mix | percent | 6.9124 | 93.0876 | Identifies countries leaning into solar-led renewable portfolios. |
| wind_share_of_renewable_capacity_pct | Technology mix | percent | 6.9124 | 93.0876 | Identifies countries leaning into wind-led renewable portfolios. |
| hydropower_share_of_renewable_capacity_pct | Technology mix | percent | 7.3733 | 92.6267 | Separates hydro-established systems from newer solar/wind-led transition pathways. |
| bioenergy_geothermal_share_of_renewable_capacity_pct | Technology mix | percent | 6.9124 | 93.0876 | Captures smaller dispatchable or resource-specific renewable technologies without over-fragmenting the model. |
| renewable_capacity_additions_2018_2023_mw_per_million_people | Transition momentum | MW added per million people | 6.9124 | 93.0876 | Measures recent transition momentum without rewarding countries solely for historical legacy capacity. |
| electricity_consumption_per_capita_kwh | Electricity demand intensity | kWh/person/year | 6.9124 | 93.0876 | Represents electricity demand maturity and electrification intensity. |
| total_energy_consumption_per_capita_gj | Energy demand intensity | GJ/person/year | 5.5300 | 94.4700 | Captures broader energy demand intensity beyond electricity alone. |
| total_energy_intensity_of_gdp_mj_per_usd | Energy efficiency | MJ per constant 2015 USD | 11.0599 | 88.9401 | Provides an economy-level energy efficiency signal. |
| net_energy_import_dependency_pct | Energy security | percent of total energy consumption; negative values indicate net exporters | 6.4516 | 93.5484 | Distinguishes import-dependent systems from self-sufficient or export-oriented energy economies. |
| ghg_per_capita_t_co2eq_per_capita | Emissions intensity | t CO2eq/person/year | 9.6774 | 90.3226 | Connects transition profiles to the emissions footprint experienced at a population level. |
| ghg_per_gdp_t_co2eq_per_kusd | Emissions efficiency | t CO2eq per thousand constant USD/year | 10.1382 | 89.8618 | Captures carbon intensity of economic activity. |

## Highest Missingness Among Selected Features

| feature_name | missing_pct | coverage_pct | selection_reason |
| --- | --- | --- | --- |
| renewable_electricity_share_pct | 14.2857 | 85.7143 | Selected as the clearest high-level transition outcome metric. |
| renewable_capacity_per_billion_gdp_mw | 11.5207 | 88.4793 | Selected to capture renewable build-out intensity from an investment/economic perspective. |
| total_energy_intensity_of_gdp_mj_per_usd | 11.0599 | 88.9401 | Selected because it adds an efficiency dimension not captured by per-capita energy use. |
| ghg_per_gdp_t_co2eq_per_kusd | 10.1382 | 89.8618 | Selected because it adds a decarbonization-efficiency lens distinct from per-capita emissions. |
| ghg_per_capita_t_co2eq_per_capita | 9.6774 | 90.3226 | Selected because it is comparable across countries and already validated in the master dataset. |
| hydropower_share_of_renewable_capacity_pct | 7.3733 | 92.6267 | Selected because hydro dominance is one of the most interpretable global energy-transition profiles. |
| solar_share_of_renewable_capacity_pct | 6.9124 | 93.0876 | Selected because technology mix is central to meaningful transition profiles. |
| wind_share_of_renewable_capacity_pct | 6.9124 | 93.0876 | Selected because it captures a distinct technology strategy from solar and hydro. |
| gdp_per_capita_constant_2015_usd | 6.9124 | 93.0876 | Selected as the primary economic development context variable. |
| bioenergy_geothermal_share_of_renewable_capacity_pct | 6.9124 | 93.0876 | Selected as a compact alternative to sparse individual bioenergy and geothermal shares. |

## Validation Results

- No duplicated iso3-year records in clustering dataset.
- All records are anchored to analytical year 2023.
- All selected features are present in clustering dataset.
- No raw size-dominated variables are included as clustering features.
- No selected feature is entirely missing.
- All selected clustering features are numeric and unscaled.

## Important Notes

- Missing values are preserved for the modeling phase; no imputation was performed.
- Feature values remain in their natural units; no standardization or normalization was performed.
- Percentage-share features are constrained to mathematically valid 0-100 ranges; values outside that range after a small rounding tolerance are set to missing in the derived feature only.
- Raw country-size variables are excluded from the clustering feature matrix but remain available in the master dataset for reporting context.
- The feature set prioritizes transparent country comparison over automatic dimensionality reduction or exhaustive feature subset search.
