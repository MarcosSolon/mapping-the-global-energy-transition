# Power BI Semantic Model

## 1. Recommended Star Schema

Use `FactCountryTransition` as the central fact table. Create dimensions from the already produced outputs or by referencing the loaded fact table inside Power BI.

```text
DimCountry ─────────┐
                    │
DimCluster ─────────┼── FactCountryTransition
                    │
DimRegion ──────────┤
                    │
DimIncomeGroup ─────┘

DimCluster ─────────── FactClusterProfile ───────── DimFeature
DimCluster ─────────── FactClusterCentroid
FactClusterMetrics     standalone diagnostic table
```

## 2. Tables

### FactCountryTransition

Source: `clustered_dataset.parquet`

Grain: one row per country/economy for the 2023 analytical year.

Key fields:

- `iso3`
- `country_name`
- `region`
- `income_group`
- `year`
- `cluster_id`
- `cluster_name`
- `hierarchical_cluster_id`
- `silhouette_score`

Measure fields:

- `access_to_electricity_pct`
- `gdp_per_capita_constant_2015_usd`
- `renewable_capacity_per_million_people_mw`
- `renewable_capacity_per_billion_gdp_mw`
- `renewable_generation_per_capita_kwh`
- `renewable_electricity_share_pct`
- `solar_share_of_renewable_capacity_pct`
- `wind_share_of_renewable_capacity_pct`
- `hydropower_share_of_renewable_capacity_pct`
- `bioenergy_geothermal_share_of_renewable_capacity_pct`
- `renewable_capacity_additions_2018_2023_mw_per_million_people`
- `electricity_consumption_per_capita_kwh`
- `total_energy_consumption_per_capita_gj`
- `total_energy_intensity_of_gdp_mj_per_usd`
- `net_energy_import_dependency_pct`
- `ghg_per_capita_t_co2eq_per_capita`
- `ghg_per_gdp_t_co2eq_per_kusd`

### DimCountry

Source: reference from `FactCountryTransition` or `cluster_assignment.csv`.

Fields:

- `iso3`
- `iso2`
- `country_name`
- `region`
- `income_group`
- `lending_type`
- `cluster_id`
- `cluster_name`

Use `country_name` as slicer display. Sort by `country_name`.

### DimCluster

Source: `cluster_summary.csv`.

Fields:

- `cluster_id`
- `cluster_name`
- `country_count`
- `share_of_countries_pct`
- `mean_silhouette`
- `top_regions`
- `top_income_groups`
- `top_positive_signals`
- `top_negative_signals`
- `sample_countries`

Sort `cluster_name` by `cluster_id`.

### DimRegion

Source: distinct `region` values from `DimCountry`.

Fields:

- `region`
- optional `region_sort_order`

### DimIncomeGroup

Source: distinct `income_group` values from `DimCountry`.

Recommended sort order:

1. Low income
2. Lower middle income
3. Upper middle income
4. High income
5. Not classified

### FactClusterProfile

Source: `cluster_profiles.csv`.

Grain: one row per cluster-feature pair.

Fields:

- `cluster_id`
- `cluster_name`
- `feature_name`
- `mean`
- `median`
- `std`
- `non_missing_count`
- `missing_pct`
- `z_score_relative_to_global_mean`

Use for heatmaps, radar charts, and profile tables.

### DimFeature

Create from distinct `feature_name` in `FactClusterProfile`.

Recommended fields:

- `feature_name`
- `feature_label`
- `feature_category`
- `display_order`
- `format_type`

Categories:

- Development
- Economic capacity
- Renewable intensity
- Renewable electricity
- Technology mix
- Transition momentum
- Energy demand
- Energy efficiency
- Energy security
- Emissions

### FactClusterCentroid

Source: `cluster_centroids.csv`.

Use for tooltips or exact cluster-average reference values. Keep hidden unless needed.

### FactClusterMetrics

Source: `cluster_metrics.csv`.

Use for a methodology tooltip/page only. Do not make it a primary dashboard table.

## 3. Relationships

| From Table | From Field | To Table | To Field | Cardinality | Direction |
| --- | --- | --- | --- | --- | --- |
| `DimCountry` | `iso3` | `FactCountryTransition` | `iso3` | 1:* | Single |
| `DimCluster` | `cluster_id` | `FactCountryTransition` | `cluster_id` | 1:* | Single |
| `DimRegion` | `region` | `DimCountry` | `region` | 1:* | Single |
| `DimIncomeGroup` | `income_group` | `DimCountry` | `income_group` | 1:* | Single |
| `DimCluster` | `cluster_id` | `FactClusterProfile` | `cluster_id` | 1:* | Single |
| `DimFeature` | `feature_name` | `FactClusterProfile` | `feature_name` | 1:* | Single |
| `DimCluster` | `cluster_id` | `FactClusterCentroid` | `cluster_id` | 1:1 | Single |

If cross-filtering from Region or Income Group to FactCountryTransition does not flow through `DimCountry`, create direct dimensions from fact or use bidirectional only where absolutely necessary. Prefer single-direction relationships.

## 4. Field Formatting

| Field | Format |
| --- | --- |
| `renewable_electricity_share_pct` | Percentage, 1 decimal |
| `solar_share_of_renewable_capacity_pct` | Percentage, 1 decimal |
| `wind_share_of_renewable_capacity_pct` | Percentage, 1 decimal |
| `hydropower_share_of_renewable_capacity_pct` | Percentage, 1 decimal |
| `bioenergy_geothermal_share_of_renewable_capacity_pct` | Percentage, 1 decimal |
| `access_to_electricity_pct` | Percentage, 1 decimal |
| `ghg_per_capita_t_co2eq_per_capita` | Decimal, 1 decimal, suffix `t CO2e/person` |
| `ghg_per_gdp_t_co2eq_per_kusd` | Decimal, 2 decimals |
| `gdp_per_capita_constant_2015_usd` | Currency, no decimals |
| `renewable_capacity_per_million_people_mw` | Decimal, 0 decimals |
| `renewable_generation_per_capita_kwh` | Decimal, 0 decimals |
| `electricity_consumption_per_capita_kwh` | Decimal, 0 decimals |
| `total_energy_consumption_per_capita_gj` | Decimal, 1 decimal |
| `net_energy_import_dependency_pct` | Percentage, 1 decimal; allow negative values |
| `silhouette_score` | Decimal, 3 decimals |

## 5. Hierarchies

Create these hierarchies:

Country Geography:

1. Region
2. Income Group
3. Country

Cluster:

1. Cluster Name
2. Country

Technology Mix:

1. Solar
2. Wind
3. Hydropower
4. Bioenergy + Geothermal

## 6. Hidden Fields

Hide from report view:

- `iso2`
- `lending_type`, unless used in an appendix
- `hierarchical_cluster_id`
- technical fields in `FactClusterMetrics` unless used in methodology

## 7. Data Categories

Set:

- `country_name`: Country/Region
- `iso3`: Country/Region or custom code field
- `region`: Continent/Region text

For the world map, use `country_name` as Location and include `iso3` in tooltips.
