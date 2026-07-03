# EDA Report

Generated at: 2026-06-27T04:00:33+00:00

## Scope

This report performs exploratory data analysis only. It does not rebuild ETL, download data, modify the master dataset, impute missing values, scale variables, select final features, or run machine learning.

## Dataset Load Verification

- Input file: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/processed/master_dataset.parquet`
- Rows: 2,170
- Columns: 33
- Countries/economies: 217
- Years: 2015-2024
- Memory usage: 1.17 MB
- Numeric variables: 26
- Analytical numeric variables used for correlation: 23

## Dtypes

| variable_name | dtype |
| --- | --- |
| iso3 | object |
| iso2 | object |
| country_name | object |
| region | object |
| income_group | object |
| lending_type | object |
| longitude | float64 |
| latitude | float64 |
| year | int64 |
| is_analytical_anchor_year | bool |
| access_to_electricity_pct | float64 |
| bioenergy_capacity_gw | float64 |
| bioenergy_generation_gwh | float64 |
| electricity_net_consumption_twh | float64 |
| electricity_net_generation_twh | float64 |
| gdp_constant_2015_usd | float64 |
| gdp_per_capita_constant_2015_usd | float64 |
| geothermal_capacity_gw | float64 |
| geothermal_generation_gwh | float64 |
| ghg_per_capita_t_co2eq_per_capita | float64 |
| ghg_per_gdp_t_co2eq_per_kusd | float64 |
| ghg_total_mt_co2eq | float64 |
| hydropower_capacity_gw | float64 |
| hydropower_generation_gwh | float64 |
| population | float64 |
| renewable_capacity_gw | float64 |
| renewable_generation_gwh | float64 |
| solar_capacity_gw | float64 |
| solar_generation_gwh | float64 |
| total_energy_consumption_pj | float64 |
| total_energy_production_pj | float64 |
| wind_capacity_gw | float64 |
| wind_generation_gwh | float64 |

## Variable Summary

Saved as `eda_variable_summary.csv`.

| variable_name | logical_type | source | unit | missing_pct | unique_values |
| --- | --- | --- | --- | --- | --- |
| iso3 | categorical | World Bank Countries API | code | 0.0000 | 217 |
| iso2 | categorical | World Bank Countries API | code | 0.0000 | 217 |
| country_name | categorical | World Bank Countries API | text | 0.0000 | 217 |
| region | categorical | World Bank Countries API | text | 0.0000 | 7 |
| income_group | categorical | World Bank Countries API | text | 0.0000 | 5 |
| lending_type | categorical | World Bank Countries API | text | 0.0000 | 4 |
| longitude | numeric | World Bank Countries API | decimal degrees | 2.7600 | 211 |
| latitude | numeric | World Bank Countries API | decimal degrees | 2.7600 | 211 |
| year | numeric | All sources | year | 0.0000 | 10 |
| is_analytical_anchor_year | boolean | Project specification | boolean | 0.0000 | 2 |
| access_to_electricity_pct | numeric | World Bank WDI EG.ELC.ACCS.ZS | percent of population, 0-100 | 10.8300 | 483 |
| bioenergy_capacity_gw | numeric | IRENASTAT | GW | 6.9100 | 719 |
| bioenergy_generation_gwh | numeric | IRENASTAT | GWh | 15.3900 | 1021 |
| electricity_net_consumption_twh | numeric | U.S. EIA International energy | TWh | 6.9100 | 1982 |
| electricity_net_generation_twh | numeric | U.S. EIA International energy | TWh | 6.9100 | 1968 |
| gdp_constant_2015_usd | numeric | World Bank WDI NY.GDP.MKTP.KD | constant 2015 USD | 4.8400 | 2064 |
| gdp_per_capita_constant_2015_usd | numeric | World Bank WDI NY.GDP.PCAP.KD | constant 2015 USD/person | 4.8400 | 2065 |
| geothermal_capacity_gw | numeric | IRENASTAT | GW | 6.9100 | 115 |
| geothermal_generation_gwh | numeric | IRENASTAT | GWh | 15.3900 | 211 |
| ghg_per_capita_t_co2eq_per_capita | numeric | EDGAR GHG emissions | t CO2eq/capita/year | 9.6800 | 1960 |
| ghg_per_gdp_t_co2eq_per_kusd | numeric | EDGAR GHG emissions | t CO2eq/kUSD/year | 10.1400 | 1950 |
| ghg_total_mt_co2eq | numeric | EDGAR GHG emissions | Mt CO2eq/year | 9.6800 | 1960 |
| hydropower_capacity_gw | numeric | IRENASTAT | GW | 6.9100 | 923 |
| hydropower_generation_gwh | numeric | IRENASTAT | GWh | 15.3900 | 1271 |
| population | numeric | World Bank WDI SP.POP.TOTL | persons | 0.0000 | 2170 |
| renewable_capacity_gw | numeric | IRENASTAT | GW | 6.9100 | 1794 |
| renewable_generation_gwh | numeric | IRENASTAT | GWh | 15.3900 | 1727 |
| solar_capacity_gw | numeric | IRENASTAT | GW | 6.9100 | 1577 |
| solar_generation_gwh | numeric | IRENASTAT | GWh | 15.3900 | 1500 |
| total_energy_consumption_pj | numeric | U.S. EIA International energy | PJ | 5.5300 | 2028 |
| total_energy_production_pj | numeric | U.S. EIA International energy | PJ | 5.5300 | 1831 |
| wind_capacity_gw | numeric | IRENASTAT | GW | 6.9100 | 673 |
| wind_generation_gwh | numeric | IRENASTAT | GWh | 15.3900 | 916 |

## Missing Values

- Highest missing variable: `wind_generation_gwh`
- Highest missing percentage: 15.39%
- Full missing-value analysis: `missing_analysis.md`.

## Descriptive Statistics

Saved as `descriptive_statistics.csv`. The distributions are highly right-skewed for most scale variables, especially GDP, population, generation, capacity, and emissions.

## Correlation Analysis

- Pearson matrix saved as `correlation_matrix.csv`.
- Spearman matrix saved as `spearman_correlation_matrix.csv`.
- Pairs with |Pearson correlation| > 0.90: 48

## Outlier Analysis

- Variables with at least one descriptive outlier: 24
- Top outlier country/economy: United States
- No outliers were removed.

## Country Profiles

Grouped 2023 summaries were produced by region and income group. Comparison charts are saved under `country_profiles/`.

### Region Profile Sample

| region | country_count | access_to_electricity_pct_mean | access_to_electricity_pct_median | access_to_electricity_pct_non_missing | gdp_per_capita_constant_2015_usd_mean | gdp_per_capita_constant_2015_usd_median | gdp_per_capita_constant_2015_usd_non_missing | renewable_capacity_gw_mean | renewable_capacity_gw_median | renewable_capacity_gw_non_missing | renewable_generation_gwh_mean | renewable_generation_gwh_median | renewable_generation_gwh_non_missing | ghg_per_capita_t_co2eq_per_capita_mean | ghg_per_capita_t_co2eq_per_capita_median | ghg_per_capita_t_co2eq_per_capita_non_missing | electricity_net_generation_twh_mean | electricity_net_generation_twh_median | electricity_net_generation_twh_non_missing | total_energy_consumption_pj_mean | total_energy_consumption_pj_median | total_energy_consumption_pj_non_missing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| East Asia & Pacific | 37 | 93.5694 | 100.0000 | 36 | 15,903.1108 | 5,127.8932 | 32 | 55.8037 | 0.3872 | 32 | 103,197.5969 | 783.4000 | 35 | 9.4830 | 4.8378 | 30 | 398.8027 | 11.5092 | 32 | 6,954.6002 | 188.8990 | 35 |
| Europe & Central Asia | 58 | 100.0000 | 100.0000 | 57 | 32,900.6460 | 20,126.3730 | 55 | 17.8693 | 4.7388 | 52 | 37,556.1120 | 12,030.6000 | 51 | 7.9251 | 6.6393 | 49 | 100.8904 | 34.0795 | 51 | 2,326.0473 | 790.8383 | 51 |
| Latin America & Caribbean | 42 | 97.8976 | 100.0000 | 42 | 15,385.9668 | 9,817.8638 | 39 | 8.5202 | 0.5128 | 40 | 27,558.8251 | 727.0000 | 41 | 5.0788 | 4.2050 | 39 | 45.2860 | 6.6237 | 39 | 865.6873 | 163.3463 | 39 |
| Middle East, North Africa, Afghanistan & Pakistan | 23 | 95.2739 | 100.0000 | 23 | 15,611.2143 | 5,687.8440 | 21 | 2.9201 | 0.8241 | 23 | 6,375.4691 | 2,016.4100 | 23 | 12.4668 | 5.2104 | 22 | 89.1462 | 42.3836 | 23 | 2,515.5864 | 949.8573 | 23 |
| North America | 3 | 100.0000 | 100.0000 | 3 | 75,119.8664 | 65,186.5977 | 3 | 246.4776 | 246.4776 | 2 | 690,456.5200 | 690,456.5200 | 2 | 13.9787 | 17.4020 | 3 | 1,626.9957 | 623.6768 | 3 | 37,371.2886 | 13,226.9636 | 3 |
| South Asia | 6 | 98.8333 | 99.7500 | 6 | 4,029.6134 | 2,875.7095 | 6 | 30.8681 | 2.5669 | 6 | 67,008.2333 | 9,244.8000 | 6 | 2.4343 | 2.3033 | 6 | 353.7931 | 13.9649 | 6 | 6,916.5613 | 229.8862 | 6 |
| Sub-Saharan Africa | 48 | 56.1375 | 56.0500 | 48 | 2,295.8357 | 1,188.7450 | 46 | 1.1120 | 0.2508 | 47 | 3,851.8354 | 608.9850 | 46 | 2.3885 | 1.5191 | 47 | 10.6294 | 1.9898 | 48 | 255.8035 | 72.9395 | 48 |

### Income Group Profile Sample

| income_group | country_count | access_to_electricity_pct_mean | access_to_electricity_pct_median | access_to_electricity_pct_non_missing | gdp_per_capita_constant_2015_usd_mean | gdp_per_capita_constant_2015_usd_median | gdp_per_capita_constant_2015_usd_non_missing | renewable_capacity_gw_mean | renewable_capacity_gw_median | renewable_capacity_gw_non_missing | renewable_generation_gwh_mean | renewable_generation_gwh_median | renewable_generation_gwh_non_missing | ghg_per_capita_t_co2eq_per_capita_mean | ghg_per_capita_t_co2eq_per_capita_median | ghg_per_capita_t_co2eq_per_capita_non_missing | electricity_net_generation_twh_mean | electricity_net_generation_twh_median | electricity_net_generation_twh_non_missing | total_energy_consumption_pj_mean | total_energy_consumption_pj_median | total_energy_consumption_pj_non_missing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| High income | 86 | 99.9365 | 100.0000 | 85 | 40,544.5749 | 33,208.9231 | 76 | 21.6073 | 2.8996 | 73 | 47,526.6331 | 6,308.0100 | 75 | 11.6526 | 8.0178 | 73 | 162.8049 | 30.2702 | 75 | 3,698.4920 | 645.6937 | 76 |
| Low income | 25 | 43.6600 | 40.5000 | 25 | 676.1741 | 665.5262 | 20 | 0.8305 | 0.1760 | 24 | 2,468.7335 | 387.4800 | 23 | 1.5305 | 1.1495 | 24 | 5.2960 | 0.9731 | 25 | 107.2849 | 47.2849 | 25 |
| Lower middle income | 50 | 80.8060 | 88.9000 | 50 | 2,380.2509 | 2,166.4679 | 50 | 6.5391 | 1.1374 | 50 | 16,979.4824 | 4,523.4600 | 50 | 2.3940 | 1.9659 | 48 | 69.3511 | 10.9776 | 49 | 1,341.3966 | 188.3124 | 50 |
| Not classified | 2 | 77.7000 | 77.7000 | 2 | 1,136.5962 | 1,136.5962 | 2 | 11.2966 | 11.2966 | 2 | 43,153.4150 | 43,153.4150 | 2 | 3.1894 | 3.1894 | 2 | 44.8612 | 44.8612 | 2 | 1,000.6941 | 1,000.6941 | 2 |
| Upper middle income | 54 | 97.6849 | 100.0000 | 53 | 7,134.6684 | 6,436.6113 | 54 | 35.9718 | 1.3555 | 53 | 77,915.0517 | 2,161.9000 | 54 | 6.2306 | 4.9569 | 49 | 262.8799 | 16.1850 | 51 | 5,129.0920 | 282.3284 | 52 |

## Time Evolution

Global yearly means and medians were computed for each numeric variable. Trend charts are saved under `time_evolution/`. No forecasting was performed.

## Target Variable Inspection

### Largest Variance

| variable_name | variance |
| --- | --- |
| gdp_constant_2015_usd | 3.33e+24 |
| population | 1.93e+16 |
| renewable_generation_gwh | 2.74e+10 |
| hydropower_generation_gwh | 9.51e+09 |
| wind_generation_gwh | 1.98e+09 |
| gdp_per_capita_constant_2015_usd | 6.12e+08 |
| solar_generation_gwh | 5.74e+08 |
| total_energy_consumption_pj | 1.77e+08 |
| total_energy_production_pj | 1.50e+08 |
| bioenergy_generation_gwh | 9.90e+07 |

### Lowest Variance

| variable_name | variance |
| --- | --- |
| geothermal_capacity_gw | 0.0999 |
| ghg_per_gdp_t_co2eq_per_kusd | 0.1655 |
| bioenergy_capacity_gw | 5.7004 |
| year | 8.2538 |
| ghg_per_capita_t_co2eq_per_capita | 68.3280 |
| wind_capacity_gw | 557.2271 |
| latitude | 583.6651 |
| access_to_electricity_pct | 607.3757 |
| hydropower_capacity_gw | 731.4628 |
| solar_capacity_gw | 875.5122 |

### Highest Missing Rate

| variable_name | missing_pct |
| --- | --- |
| wind_generation_gwh | 15.3900 |
| renewable_generation_gwh | 15.3900 |
| geothermal_generation_gwh | 15.3900 |
| bioenergy_generation_gwh | 15.3900 |
| hydropower_generation_gwh | 15.3900 |
| solar_generation_gwh | 15.3900 |
| access_to_electricity_pct | 10.8300 |
| ghg_per_gdp_t_co2eq_per_kusd | 10.1400 |
| ghg_total_mt_co2eq | 9.6800 |
| ghg_per_capita_t_co2eq_per_capita | 9.6800 |

### Strongest Correlations

| variable_1 | variable_2 | pearson_correlation | spearman_correlation |
| --- | --- | --- | --- |
| electricity_net_consumption_twh | electricity_net_generation_twh | 0.9995 | 0.9871 |
| electricity_net_generation_twh | total_energy_consumption_pj | 0.9914 | 0.9658 |
| geothermal_capacity_gw | geothermal_generation_gwh | 0.9911 | 0.9616 |
| hydropower_capacity_gw | hydropower_generation_gwh | 0.9903 | 0.9832 |
| electricity_net_consumption_twh | total_energy_consumption_pj | 0.9903 | 0.9732 |
| solar_capacity_gw | solar_generation_gwh | 0.9876 | 0.9819 |
| electricity_net_generation_twh | ghg_total_mt_co2eq | 0.9869 | 0.9133 |
| electricity_net_consumption_twh | ghg_total_mt_co2eq | 0.9845 | 0.9112 |
| renewable_capacity_gw | renewable_generation_gwh | 0.9845 | 0.9836 |
| wind_capacity_gw | wind_generation_gwh | 0.9831 | 0.9871 |

### Largest Dynamic Range

| variable_name | dynamic_range |
| --- | --- |
| gdp_constant_2015_usd | 2.26e+13 |
| population | 1.45e+09 |
| renewable_generation_gwh | 2.84e+06 |
| hydropower_generation_gwh | 1.32e+06 |
| wind_generation_gwh | 886,550.5900 |
| solar_generation_gwh | 583,875.1100 |
| gdp_per_capita_constant_2015_usd | 246,915.8173 |
| total_energy_consumption_pj | 179,970.6626 |
| bioenergy_generation_gwh | 140,100.0000 |
| total_energy_production_pj | 137,956.2197 |

## Data Quality Assessment

### Strengths

- The dataset has a clean country-year grain with no duplicate `iso3 + year` records.
- ISO-3 identifiers are standardized and validated.
- The master table integrates renewable, macroeconomic, emissions, electricity, and energy-system measures from official sources.
- The 2023 analytical anchor is well supported across most variables.
- Missingness is transparent and concentrated in predictable source-specific areas, especially renewable generation and emissions coverage for smaller economies.

### Limitations and Potential Biases

- The country spine follows World Bank non-aggregate countries/economies, so some territories in IRENA, EDGAR, or EIA are excluded from the master table.
- Scale variables such as GDP, population, emissions, and electricity generation are heavily right-skewed and dominated by large economies.
- IRENA generation currently ends in 2023 while capacity extends to 2024; this is compatible with the 2023 anchor year but important for time comparisons.
- EIA energy variables come from selected annual International bulk series and should be interpreted as source-reported national energy-system measures.
- EDGAR emissions include methodology and licensing caveats related to underlying component datasets.

## Recommendations for the Next Milestone

### Feature Engineering Candidates

- Renewable electricity share using renewable generation and total electricity generation.
- Renewable capacity per capita using IRENA capacity and World Bank population.
- Solar, wind, hydro, bioenergy, and geothermal shares of renewable capacity.
- Energy consumption per capita and electricity generation/consumption per capita.
- Net energy balance proxy using EIA production and consumption.
- Emissions intensity and emissions per capita from EDGAR, with source-unit verification retained.
- Five-year capacity growth from 2018 to 2023.

### Possible Transformations

- Log transformations for highly skewed scale variables.
- Per-capita or intensity transformations before clustering.
- Ratio/share features for technology mix and energy-system composition.
- Missingness flags for selected variables if imputation is later considered.

### Candidate Variables for Clustering

- `access_to_electricity_pct`
- `gdp_per_capita_constant_2015_usd`
- renewable capacity and generation intensity measures derived later
- renewable technology mix shares derived later
- `ghg_per_capita_t_co2eq_per_capita`
- `ghg_per_gdp_t_co2eq_per_kusd`
- electricity and total energy per-capita measures derived later

### Variables That Should Not Be Used Directly in Clustering

- Identifiers and labels: `iso3`, `iso2`, `country_name`.
- Metadata filters: `region`, `income_group`, `lending_type`.
- Coordinates: `longitude`, `latitude`.
- Raw size-dominated totals such as total GDP, population, total emissions, total generation, and total capacity unless transformed or used only for interpretation.
- `year` and `is_analytical_anchor_year`.

## Readiness Assessment

The dataset is ready for feature engineering and clustering preparation. The next step should create derived, comparable, normalized business features; it should not feed raw scale variables directly into clustering.
