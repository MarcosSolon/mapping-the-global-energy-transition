# Correlation Report

Generated at: 2026-06-27T04:00:33+00:00

Pearson and Spearman correlations were computed for analytical numeric variables only. Metadata fields such as `year`, `longitude`, and `latitude` were excluded from this correlation screen. No variables were removed.

## Strongest Positive Pearson Correlations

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
| ghg_total_mt_co2eq | total_energy_consumption_pj | 0.9822 | 0.9312 |
| renewable_capacity_gw | wind_capacity_gw | 0.9817 | 0.6859 |
| hydropower_capacity_gw | renewable_generation_gwh | 0.9743 | 0.9142 |
| bioenergy_capacity_gw | bioenergy_generation_gwh | 0.9664 | 0.9795 |
| hydropower_generation_gwh | renewable_generation_gwh | 0.9600 | 0.9131 |
| electricity_net_generation_twh | renewable_generation_gwh | 0.9581 | 0.8173 |
| electricity_net_consumption_twh | renewable_generation_gwh | 0.9580 | 0.8055 |
| renewable_capacity_gw | wind_generation_gwh | 0.9519 | 0.6720 |
| renewable_generation_gwh | wind_capacity_gw | 0.9503 | 0.6348 |
| renewable_capacity_gw | solar_capacity_gw | 0.9469 | 0.7203 |
| solar_generation_gwh | wind_capacity_gw | 0.9450 | 0.7038 |
| ghg_total_mt_co2eq | renewable_generation_gwh | 0.9449 | 0.7311 |
| total_energy_consumption_pj | total_energy_production_pj | 0.9440 | 0.8853 |
| electricity_net_consumption_twh | renewable_capacity_gw | 0.9414 | 0.8422 |
| renewable_capacity_gw | solar_generation_gwh | 0.9412 | 0.6908 |

## Strongest Negative Pearson Correlations

| variable_1 | variable_2 | pearson_correlation | spearman_correlation |
| --- | --- | --- | --- |
| access_to_electricity_pct | ghg_per_gdp_t_co2eq_per_kusd | -0.3144 | -0.4535 |
| gdp_per_capita_constant_2015_usd | ghg_per_gdp_t_co2eq_per_kusd | -0.2577 | -0.5772 |
| geothermal_capacity_gw | ghg_per_gdp_t_co2eq_per_kusd | -0.0720 | -0.1585 |
| geothermal_generation_gwh | ghg_per_gdp_t_co2eq_per_kusd | -0.0705 | -0.1728 |
| bioenergy_capacity_gw | ghg_per_gdp_t_co2eq_per_kusd | -0.0667 | -0.2788 |
| gdp_per_capita_constant_2015_usd | population | -0.0657 | -0.3109 |
| bioenergy_generation_gwh | ghg_per_gdp_t_co2eq_per_kusd | -0.0639 | -0.2822 |
| gdp_constant_2015_usd | ghg_per_gdp_t_co2eq_per_kusd | -0.0465 | -0.1554 |
| ghg_per_gdp_t_co2eq_per_kusd | wind_generation_gwh | -0.0238 | -0.3084 |
| ghg_per_gdp_t_co2eq_per_kusd | solar_generation_gwh | -0.0229 | -0.2101 |
| ghg_per_gdp_t_co2eq_per_kusd | wind_capacity_gw | -0.0198 | -0.3260 |
| ghg_per_capita_t_co2eq_per_capita | population | -0.0190 | -0.0628 |
| ghg_per_gdp_t_co2eq_per_kusd | renewable_capacity_gw | -0.0187 | -0.1639 |
| ghg_per_gdp_t_co2eq_per_kusd | solar_capacity_gw | -0.0171 | -0.2596 |
| ghg_per_gdp_t_co2eq_per_kusd | hydropower_capacity_gw | -0.0168 | -0.0697 |
| ghg_per_gdp_t_co2eq_per_kusd | renewable_generation_gwh | -0.0162 | -0.1094 |
| ghg_per_gdp_t_co2eq_per_kusd | hydropower_generation_gwh | -0.0030 | -0.0242 |
| ghg_per_gdp_t_co2eq_per_kusd | population | -0.0030 | 0.2152 |
| electricity_net_consumption_twh | ghg_per_gdp_t_co2eq_per_kusd | 0.0004 | -0.0612 |
| electricity_net_generation_twh | ghg_per_gdp_t_co2eq_per_kusd | 0.0013 | -0.0310 |
| ghg_per_gdp_t_co2eq_per_kusd | total_energy_consumption_pj | 0.0052 | -0.0021 |
| ghg_per_gdp_t_co2eq_per_kusd | ghg_total_mt_co2eq | 0.0058 | 0.1812 |
| ghg_per_gdp_t_co2eq_per_kusd | total_energy_production_pj | 0.0377 | 0.1536 |
| access_to_electricity_pct | population | 0.0407 | -0.2474 |
| geothermal_capacity_gw | ghg_per_capita_t_co2eq_per_capita | 0.0453 | 0.1262 |

## Variables with |Pearson Correlation| > 0.90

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
| ghg_total_mt_co2eq | total_energy_consumption_pj | 0.9822 | 0.9312 |
| renewable_capacity_gw | wind_capacity_gw | 0.9817 | 0.6859 |
| hydropower_capacity_gw | renewable_generation_gwh | 0.9743 | 0.9142 |
| bioenergy_capacity_gw | bioenergy_generation_gwh | 0.9664 | 0.9795 |
| hydropower_generation_gwh | renewable_generation_gwh | 0.9600 | 0.9131 |
| electricity_net_generation_twh | renewable_generation_gwh | 0.9581 | 0.8173 |
| electricity_net_consumption_twh | renewable_generation_gwh | 0.9580 | 0.8055 |
| renewable_capacity_gw | wind_generation_gwh | 0.9519 | 0.6720 |
| renewable_generation_gwh | wind_capacity_gw | 0.9503 | 0.6348 |
| renewable_capacity_gw | solar_capacity_gw | 0.9469 | 0.7203 |
| solar_generation_gwh | wind_capacity_gw | 0.9450 | 0.7038 |
| ghg_total_mt_co2eq | renewable_generation_gwh | 0.9449 | 0.7311 |
| total_energy_consumption_pj | total_energy_production_pj | 0.9440 | 0.8853 |
| electricity_net_consumption_twh | renewable_capacity_gw | 0.9414 | 0.8422 |
| renewable_capacity_gw | solar_generation_gwh | 0.9412 | 0.6908 |
| solar_generation_gwh | wind_generation_gwh | 0.9401 | 0.6887 |
| electricity_net_generation_twh | renewable_capacity_gw | 0.9398 | 0.8474 |
| electricity_net_consumption_twh | wind_capacity_gw | 0.9362 | 0.6541 |
| solar_capacity_gw | wind_capacity_gw | 0.9354 | 0.7248 |
| electricity_net_generation_twh | wind_capacity_gw | 0.9331 | 0.6333 |
| renewable_generation_gwh | wind_generation_gwh | 0.9330 | 0.6276 |
| electricity_net_consumption_twh | wind_generation_gwh | 0.9315 | 0.6373 |
| ghg_total_mt_co2eq | hydropower_capacity_gw | 0.9308 | 0.6353 |
| renewable_generation_gwh | total_energy_consumption_pj | 0.9286 | 0.7578 |
| electricity_net_generation_twh | wind_generation_gwh | 0.9281 | 0.6158 |
| electricity_net_generation_twh | hydropower_capacity_gw | 0.9255 | 0.7067 |
| electricity_net_consumption_twh | hydropower_capacity_gw | 0.9232 | 0.6909 |
| hydropower_capacity_gw | renewable_capacity_gw | 0.9183 | 0.8958 |
| solar_capacity_gw | wind_generation_gwh | 0.9151 | 0.7056 |
| gdp_constant_2015_usd | total_energy_consumption_pj | 0.9142 | 0.9570 |
| ghg_total_mt_co2eq | renewable_capacity_gw | 0.9136 | 0.7550 |
| electricity_net_generation_twh | total_energy_production_pj | 0.9126 | 0.8831 |
| hydropower_generation_gwh | renewable_capacity_gw | 0.9126 | 0.8734 |
| electricity_net_consumption_twh | total_energy_production_pj | 0.9104 | 0.8720 |
| ghg_total_mt_co2eq | hydropower_generation_gwh | 0.9090 | 0.6028 |
| ghg_total_mt_co2eq | total_energy_production_pj | 0.9078 | 0.8846 |
| total_energy_consumption_pj | wind_generation_gwh | 0.9027 | 0.6034 |
| hydropower_capacity_gw | total_energy_consumption_pj | 0.9014 | 0.6425 |

## Heatmaps

- `correlation/pearson_correlation_heatmap.svg`
- `correlation/spearman_correlation_heatmap.svg`
