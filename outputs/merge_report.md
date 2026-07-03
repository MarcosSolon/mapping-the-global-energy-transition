# Merge Report

Generated at: 2026-06-27T03:42:07+00:00

## Merge Strategy

The master dataset uses the World Bank Countries API non-aggregate country/economy list as the canonical ISO-3 spine. The grain is one row per `iso3 + year` for years 2015-2024. All source facts were left-joined onto this spine using `iso3` and `year`.

No source row was merged without a documented country mapping. Source country-year keys outside the canonical spine were excluded from the master table and recorded in the country mapping report.

## Merge Summary

| source | join_type | merge_keys | master_rows_before | master_rows_after | source_country_year_keys | matched_country_year_keys | dropped_source_country_year_keys | added_columns | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| World Bank WDI | left join onto World Bank country-year spine | iso3, year | 2170 | 2170 | 2170 | 2170 | 0 | access_to_electricity_pct, gdp_constant_2015_usd, gdp_per_capita_constant_2015_usd, population |  |
| IRENA capacity | left join onto World Bank country-year spine | iso3, year | 2170 | 2170 | 2020 | 2020 | 0 | bioenergy_capacity_gw, geothermal_capacity_gw, hydropower_capacity_gw, renewable_capacity_gw, solar_capacity_gw, wind_capacity_gw | Capacity converted from MW to GW. |
| IRENA generation | left join onto World Bank country-year spine | iso3, year | 2170 | 2170 | 1836 | 1836 | 0 | bioenergy_generation_gwh, geothermal_generation_gwh, hydropower_generation_gwh, renewable_generation_gwh, solar_generation_gwh, wind_generation_gwh | Generation retained in GWh. |
| EDGAR GHG | left join onto World Bank country-year spine | iso3, year | 2170 | 2170 | 1960 | 1960 | 0 | ghg_per_capita_t_co2eq_per_capita, ghg_per_gdp_t_co2eq_per_kusd, ghg_total_mt_co2eq | EDGAR units retained from workbook: Mt CO2eq, t CO2eq/capita, t CO2eq/kUSD. |
| U.S. EIA International | left join onto World Bank country-year spine | iso3, year | 2170 | 2170 | 2050 | 2050 | 0 | electricity_net_consumption_twh, electricity_net_generation_twh, total_energy_consumption_pj, total_energy_production_pj | Electricity converted from billion kWh to TWh; energy converted from quadrillion Btu to PJ. |
