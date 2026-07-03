# Feature Selection Report

Generated at: 2026-06-27T19:58:56+00:00

## Selection Principles

- Prioritize intensity, share, mix, efficiency, per-capita, and momentum indicators.
- Avoid raw country-size totals because EDA showed they are skewed and scale-dominated.
- Avoid redundant variables unless they represent clearly different business concepts.
- Preserve interpretability over mathematical complexity.

## Selection Summary

- Candidate features evaluated: 48
- Selected features: 17
- Excluded features: 31
- Selected feature pairs with |Pearson correlation| > 0.90: 1

## Selected Feature Dictionary

| feature_name | definition | formula | source_variables | unit | missing_pct | selection_reason |
| --- | --- | --- | --- | --- | --- | --- |
| access_to_electricity_pct | Population share with access to electricity. | Direct from master_dataset. | access_to_electricity_pct | percent, 0-100 | 0.9217 | Selected because it is highly interpretable, has strong coverage, and captures transition readiness. |
| gdp_per_capita_constant_2015_usd | Economic output per person in constant 2015 US dollars. | Direct from master_dataset. | gdp_per_capita_constant_2015_usd | constant 2015 USD/person | 6.9124 | Selected as the primary economic development context variable. |
| renewable_capacity_per_million_people_mw | Installed renewable power capacity relative to population. | (renewable_capacity_gw * 1,000) / (population / 1,000,000) | renewable_capacity_gw; population | MW per million people | 6.9124 | Selected because it replaces raw installed capacity with a comparable intensity metric. |
| renewable_capacity_per_billion_gdp_mw | Installed renewable power capacity relative to economic output. | (renewable_capacity_gw * 1,000) / (gdp_constant_2015_usd / 1,000,000,000) | renewable_capacity_gw; gdp_constant_2015_usd | MW per billion constant 2015 USD | 11.5207 | Selected to capture renewable build-out intensity from an investment/economic perspective. |
| renewable_generation_per_capita_kwh | Annual renewable electricity generation per person. | (renewable_generation_gwh * 1,000,000) / population | renewable_generation_gwh; population | kWh/person/year | 5.9908 | Selected because generation intensity complements capacity intensity. |
| renewable_electricity_share_pct | Renewable electricity generation as a share of total net electricity generation. | renewable_generation_gwh / (electricity_net_generation_twh * 1,000) * 100 | renewable_generation_gwh; electricity_net_generation_twh | percent | 14.2857 | Selected as the clearest high-level transition outcome metric. |
| solar_share_of_renewable_capacity_pct | Solar capacity share of total renewable capacity. | solar_capacity_gw / renewable_capacity_gw * 100 | solar_capacity_gw; renewable_capacity_gw | percent | 6.9124 | Selected because technology mix is central to meaningful transition profiles. |
| wind_share_of_renewable_capacity_pct | Wind capacity share of total renewable capacity. | wind_capacity_gw / renewable_capacity_gw * 100 | wind_capacity_gw; renewable_capacity_gw | percent | 6.9124 | Selected because it captures a distinct technology strategy from solar and hydro. |
| hydropower_share_of_renewable_capacity_pct | Hydropower capacity share of total renewable capacity. | hydropower_capacity_gw / renewable_capacity_gw * 100 | hydropower_capacity_gw; renewable_capacity_gw | percent | 7.3733 | Selected because hydro dominance is one of the most interpretable global energy-transition profiles. |
| bioenergy_geothermal_share_of_renewable_capacity_pct | Combined bioenergy and geothermal capacity share of total renewable capacity. | (bioenergy_capacity_gw + geothermal_capacity_gw) / renewable_capacity_gw * 100 | bioenergy_capacity_gw; geothermal_capacity_gw; renewable_capacity_gw | percent | 6.9124 | Selected as a compact alternative to sparse individual bioenergy and geothermal shares. |
| renewable_capacity_additions_2018_2023_mw_per_million_people | Five-year renewable capacity additions relative to population. | ((renewable_capacity_gw_2023 - renewable_capacity_gw_2018) * 1,000) / (population_2023 / 1,000,000) | renewable_capacity_gw; population | MW added per million people | 6.9124 | Selected instead of percentage growth because it is less distorted by very small 2018 baselines. |
| electricity_consumption_per_capita_kwh | Annual net electricity consumption per person. | (electricity_net_consumption_twh * 1,000,000,000) / population | electricity_net_consumption_twh; population | kWh/person/year | 6.9124 | Selected over generation per capita because consumption is more directly tied to end-use energy needs. |
| total_energy_consumption_per_capita_gj | Annual total energy consumption per person. | (total_energy_consumption_pj * 1,000,000) / population | total_energy_consumption_pj; population | GJ/person/year | 5.5300 | Selected because countries can have similar renewable electricity shares but very different total energy footprints. |
| total_energy_intensity_of_gdp_mj_per_usd | Total energy consumption per unit of economic output. | (total_energy_consumption_pj * 1,000,000,000) / gdp_constant_2015_usd | total_energy_consumption_pj; gdp_constant_2015_usd | MJ per constant 2015 USD | 11.0599 | Selected because it adds an efficiency dimension not captured by per-capita energy use. |
| net_energy_import_dependency_pct | Net energy import dependency proxy based on production and consumption. | (total_energy_consumption_pj - total_energy_production_pj) / total_energy_consumption_pj * 100 | total_energy_consumption_pj; total_energy_production_pj | percent of total energy consumption; negative values indicate net exporters | 6.4516 | Selected over self-sufficiency ratio because the import-dependency framing is more intuitive for business interpretation. |
| ghg_per_capita_t_co2eq_per_capita | Greenhouse gas emissions per person. | Direct from master_dataset. | ghg_per_capita_t_co2eq_per_capita | t CO2eq/person/year | 9.6774 | Selected because it is comparable across countries and already validated in the master dataset. |
| ghg_per_gdp_t_co2eq_per_kusd | Greenhouse gas emissions per unit of economic output. | Direct from master_dataset. | ghg_per_gdp_t_co2eq_per_kusd | t CO2eq per thousand constant USD/year | 10.1382 | Selected because it adds a decarbonization-efficiency lens distinct from per-capita emissions. |

## Excluded Features

| feature_name | candidate_type | missing_pct | max_abs_correlation_with_selected | most_correlated_selected_feature | selection_reason |
| --- | --- | --- | --- | --- | --- |
| renewable_generation_per_billion_gdp_gwh | engineered | 10.5991 | 0.9360 | renewable_capacity_per_billion_gdp_mw | Excluded to reduce redundancy with renewable capacity per GDP, renewable generation per capita, and renewable share. |
| renewable_capacity_growth_2018_2023_pct | engineered | 6.9124 | 0.3081 | wind_share_of_renewable_capacity_pct | Excluded from the final matrix because very small 2018 baselines create unstable percentage growth values. |
| non_hydro_renewable_capacity_share_pct | engineered | 6.9124 | 0.9952 | hydropower_share_of_renewable_capacity_pct | Excluded because it is nearly the complement of hydropower share and duplicates selected technology-mix variables. |
| bioenergy_share_of_renewable_capacity_pct | engineered | 6.9124 | 0.9278 | bioenergy_geothermal_share_of_renewable_capacity_pct | Excluded because the combined bioenergy/geothermal share is more stable and avoids over-fragmenting small technologies. |
| geothermal_share_of_renewable_capacity_pct | engineered | 6.9124 | 0.4637 | bioenergy_geothermal_share_of_renewable_capacity_pct | Excluded because geothermal is geographically sparse and better represented in a combined small-technology share. |
| solar_share_of_renewable_generation_pct | engineered | 6.4516 | 0.9531 | solar_share_of_renewable_capacity_pct | Excluded because capacity mix has better coverage and cleaner strategic interpretation for clustering. |
| wind_share_of_renewable_generation_pct | engineered | 6.4516 | 0.9526 | wind_share_of_renewable_capacity_pct | Excluded because capacity mix has better coverage and cleaner strategic interpretation for clustering. |
| hydropower_share_of_renewable_generation_pct | engineered | 6.4516 | 0.9606 | hydropower_share_of_renewable_capacity_pct | Excluded because it overlaps with hydropower capacity share and renewable electricity share. |
| bioenergy_geothermal_share_of_renewable_generation_pct | engineered | 6.4516 | 0.8386 | bioenergy_geothermal_share_of_renewable_capacity_pct | Excluded because generation coverage is weaker and the selected capacity share already captures this strategic dimension. |
| electricity_generation_per_capita_kwh | engineered | 6.9124 | 0.9797 | electricity_consumption_per_capita_kwh | Excluded because it is highly redundant with electricity consumption per capita in the EDA correlation structure. |
| energy_production_per_capita_gj | engineered | 5.5300 | 0.7901 | ghg_per_capita_t_co2eq_per_capita | Excluded because net energy import dependency captures the relevant business concept with less size-intensity overlap. |
| energy_self_sufficiency_ratio | engineered | 6.4516 | 1.0000 | net_energy_import_dependency_pct | Excluded because it is algebraically redundant with net energy import dependency. |
| gdp_constant_2015_usd | raw_total | 6.9124 | 0.1914 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| population | raw_total | 0.0000 | 0.0881 | wind_share_of_renewable_capacity_pct | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| renewable_capacity_gw | raw_total | 6.9124 | 0.1863 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| renewable_generation_gwh | raw_total | 5.9908 | 0.1888 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| electricity_net_generation_twh | raw_total | 6.9124 | 0.1575 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| electricity_net_consumption_twh | raw_total | 6.9124 | 0.1579 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| total_energy_consumption_pj | raw_total | 5.5300 | 0.1554 | ghg_per_capita_t_co2eq_per_capita | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| total_energy_production_pj | raw_total | 5.5300 | 0.2569 | ghg_per_capita_t_co2eq_per_capita | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| ghg_total_mt_co2eq | raw_total | 9.6774 | 0.1223 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| solar_capacity_gw | raw_total | 6.9124 | 0.1825 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| wind_capacity_gw | raw_total | 6.9124 | 0.1896 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| hydropower_capacity_gw | raw_total | 6.9124 | 0.1830 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| bioenergy_capacity_gw | raw_total | 6.9124 | 0.2196 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| geothermal_capacity_gw | raw_total | 6.9124 | 0.2668 | bioenergy_geothermal_share_of_renewable_capacity_pct | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| solar_generation_gwh | raw_total | 5.9908 | 0.1918 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| wind_generation_gwh | raw_total | 5.9908 | 0.1987 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| hydropower_generation_gwh | raw_total | 5.9908 | 0.1730 | renewable_capacity_per_million_people_mw | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| bioenergy_generation_gwh | raw_total | 5.9908 | 0.2256 | renewable_capacity_additions_2018_2023_mw_per_million_people | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |
| geothermal_generation_gwh | raw_total | 5.9908 | 0.2525 | bioenergy_geothermal_share_of_renewable_capacity_pct | Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile. |

## Exclusion Profile

| candidate_type | excluded_count |
| --- | --- |
| raw_total | 19 |
| engineered | 12 |

## High Correlation Review Among Selected Features

| feature_1 | feature_2 | pearson_correlation | abs_pearson_correlation |
| --- | --- | --- | --- |
| renewable_capacity_per_million_people_mw | renewable_generation_per_capita_kwh | 0.9013 | 0.9013 |

These pairs should be reviewed before modeling. They are retained only when the business concepts are meaningfully distinct and the retained combination improves profile explainability.

## Remaining Limitations

- The final matrix still contains missing values because imputation belongs to the modeling-preparation phase.
- Percentage shares can be undefined when a country has no renewable capacity or no reported renewable generation.
- Cross-source percentage shares that exceed valid mathematical bounds are treated as missing in the derived feature and documented through coverage metrics.
- Growth metrics depend on both 2018 and 2023 reporting availability.
- Some EIA-derived energy security metrics are proxies based on production and consumption rather than full trade-balance accounting.
- Feature selection prioritizes interpretability and country comparability. It is not an exhaustive optimization over every possible unsupervised feature subset.
