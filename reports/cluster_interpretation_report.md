# Cluster Interpretation Report

Generated at: 2026-06-27T20:02:40+00:00

## Executive Interpretation

The recommended solution uses K=3. Cluster labels are descriptive portfolio names derived from observed feature profiles, not external assumptions. The labels are shorthand for average statistical patterns and should not be read as official classifications, rankings, causal explanations or forecasts.

## Cluster Summary

| cluster_id | cluster_name | country_count | top_regions | top_income_groups | top_positive_signals | top_negative_signals |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Advanced Renewable Capacity Leaders | 23 | Europe & Central Asia (18); East Asia & Pacific (2); North America (2) | High income (22); Lower middle income (1) | renewable_capacity_per_million_people_mw (2.08z); renewable_capacity_additions_2018_2023_mw_per_million_people (1.94z); gdp_per_capita_constant_2015_usd (1.63z); renewable_generation_per_capita_kwh (1.55z) | total_energy_intensity_of_gdp_mj_per_usd (-0.50z); ghg_per_gdp_t_co2eq_per_kusd (-0.47z); solar_share_of_renewable_capacity_pct (-0.44z); hydropower_share_of_renewable_capacity_pct (-0.03z) |
| 2 | Hydro-Renewable Electricity Systems | 91 | Sub-Saharan Africa (33); Europe & Central Asia (20); Latin America & Caribbean (19) | Lower middle income (31); Upper middle income (31); Low income (18) | hydropower_share_of_renewable_capacity_pct (0.87z); renewable_electricity_share_pct (0.54z); renewable_capacity_per_billion_gdp_mw (0.17z); bioenergy_geothermal_share_of_renewable_capacity_pct (0.13z) | solar_share_of_renewable_capacity_pct (-0.77z); gdp_per_capita_constant_2015_usd (-0.48z); electricity_consumption_per_capita_kwh (-0.44z); wind_share_of_renewable_capacity_pct (-0.40z) |
| 3 | Solar-Leaning Low-Renewable-Share Systems | 103 | Latin America & Caribbean (23); East Asia & Pacific (23); Europe & Central Asia (20) | High income (55); Upper middle income (23); Lower middle income (18) | solar_share_of_renewable_capacity_pct (0.88z); ghg_per_capita_t_co2eq_per_capita (0.25z); access_to_electricity_pct (0.21z); wind_share_of_renewable_capacity_pct (0.17z) | hydropower_share_of_renewable_capacity_pct (-0.86z); renewable_electricity_share_pct (-0.72z); renewable_capacity_per_billion_gdp_mw (-0.29z); renewable_capacity_per_million_people_mw (-0.26z) |

## Cluster-by-Cluster Profiles

### Cluster 1: Advanced Renewable Capacity Leaders

- Countries: 23 (10.6% of the dataset)
- Mean silhouette: 0.046
- Representative countries: Australia; Austria; Belgium; Bhutan; Canada; Switzerland; Germany; Denmark; Spain; Finland

Strongest positive signals:

| feature_name | mean | median | z_score_relative_to_global_mean |
| --- | --- | --- | --- |
| renewable_capacity_per_million_people_mw | 2,502.8503 | 1,941.7589 | 2.0823 |
| renewable_capacity_additions_2018_2023_mw_per_million_people | 645.4010 | 617.5090 | 1.9405 |
| gdp_per_capita_constant_2015_usd | 60,778.3305 | 50,960.7745 | 1.6285 |
| renewable_generation_per_capita_kwh | 8,512.6344 | 4,569.5513 | 1.5467 |
| electricity_consumption_per_capita_kwh | 11,039.6989 | 8,073.5040 | 1.3729 |

Strongest negative signals:

| feature_name | mean | median | z_score_relative_to_global_mean |
| --- | --- | --- | --- |
| total_energy_intensity_of_gdp_mj_per_usd | 4.2950 | 3.6638 | -0.5010 |
| ghg_per_gdp_t_co2eq_per_kusd | 0.1635 | 0.1304 | -0.4746 |
| solar_share_of_renewable_capacity_pct | 24.8025 | 22.9957 | -0.4363 |
| hydropower_share_of_renewable_capacity_pct | 40.7295 | 26.7953 | -0.0299 |
| net_energy_import_dependency_pct | 10.6245 | 61.6779 | 0.0154 |

### Cluster 2: Hydro-Renewable Electricity Systems

- Countries: 91 (41.9% of the dataset)
- Mean silhouette: 0.214
- Representative countries: Afghanistan; Angola; Albania; Andorra; Argentina; Armenia; Azerbaijan; Burundi; Bosnia and Herzegovina; Belize

Strongest positive signals:

| feature_name | mean | median | z_score_relative_to_global_mean |
| --- | --- | --- | --- |
| hydropower_share_of_renewable_capacity_pct | 73.9914 | 78.2442 | 0.8688 |
| renewable_electricity_share_pct | 51.7294 | 49.0833 | 0.5424 |
| renewable_capacity_per_billion_gdp_mw | 63.8128 | 38.7477 | 0.1693 |
| bioenergy_geothermal_share_of_renewable_capacity_pct | 7.7420 | 1.6237 | 0.1332 |
| ghg_per_gdp_t_co2eq_per_kusd | 0.4318 | 0.3707 | 0.1135 |

Strongest negative signals:

| feature_name | mean | median | z_score_relative_to_global_mean |
| --- | --- | --- | --- |
| solar_share_of_renewable_capacity_pct | 13.2021 | 8.0544 | -0.7686 |
| gdp_per_capita_constant_2015_usd | 5,173.7567 | 3,744.6976 | -0.4798 |
| electricity_consumption_per_capita_kwh | 1,455.1174 | 922.9392 | -0.4435 |
| wind_share_of_renewable_capacity_pct | 4.9135 | 0.0741 | -0.4032 |
| renewable_capacity_additions_2018_2023_mw_per_million_people | 51.5312 | 16.0266 | -0.3976 |

### Cluster 3: Solar-Leaning Low-Renewable-Share Systems

- Countries: 103 (47.5% of the dataset)
- Mean silhouette: 0.158
- Representative countries: Aruba; United Arab Emirates; American Samoa; Antigua and Barbuda; Benin; Burkina Faso; Bangladesh; Bulgaria; Bahrain; Bahamas, The

Strongest positive signals:

| feature_name | mean | median | z_score_relative_to_global_mean |
| --- | --- | --- | --- |
| solar_share_of_renewable_capacity_pct | 70.5866 | 76.9851 | 0.8752 |
| ghg_per_capita_t_co2eq_per_capita | 8.7264 | 4.9569 | 0.2458 |
| access_to_electricity_pct | 92.9245 | 100.0000 | 0.2114 |
| wind_share_of_renewable_capacity_pct | 15.0835 | 5.0662 | 0.1667 |
| total_energy_consumption_per_capita_gj | 175.9835 | 75.3544 | 0.1499 |

Strongest negative signals:

| feature_name | mean | median | z_score_relative_to_global_mean |
| --- | --- | --- | --- |
| hydropower_share_of_renewable_capacity_pct | 9.9357 | 0.0593 | -0.8618 |
| renewable_electricity_share_pct | 13.0934 | 9.9951 | -0.7192 |
| renewable_capacity_per_billion_gdp_mw | 23.3949 | 14.9878 | -0.2934 |
| renewable_capacity_per_million_people_mw | 273.3401 | 112.0652 | -0.2612 |
| renewable_generation_per_capita_kwh | 507.5232 | 213.9364 | -0.2368 |

## Strengths

- The final feature space emphasizes comparable transition indicators rather than raw country size.
- The model combines electricity transition, technology mix, energy demand, emissions intensity, energy security, and development context.
- All countries remain in the analysis through documented median imputation.

## Limitations

- Missing values remain analytically relevant because imputation can pull countries toward the global median on affected variables.
- Some clusters overlap because national energy-transition profiles exist on continua rather than clean natural classes.
- K-Means assumes roughly spherical clusters in scaled Euclidean space.
- Energy import dependency is a production-consumption proxy, not a full trade-accounting measure.
- Cluster labels are based on observed feature distributions and should not be interpreted as performance grades.
- The analysis does not identify causes of transition outcomes. It groups countries by measured similarities only.
- Country membership can be sensitive to preprocessing choices, especially scaling, imputation and the inclusion of technology-mix shares.

## Readiness for Power BI Storytelling

The clustered dataset is ready for BI and storytelling. The recommended dashboard layer should expose cluster membership, country profiles, cluster summaries, feature comparisons, and caveats around missingness and overlapping clusters.
