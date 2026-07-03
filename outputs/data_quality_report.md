# Data Quality Report

Generated at: 2026-06-27T03:42:07+00:00

## Validation Summary

- Final rows: 2,170
- Final countries/economies: 217
- Year range: 2015-2024
- Analytical anchor year: 2023
- Duplicate `iso3 + year` records: 0
- Duplicate variable names: 0
- Invalid ISO-3 codes: 0

## Source Quality Notes

### World Bank WDI

- Raw/source rows inspected: 10,640
- Usable rows or selected series after mapping/filtering: 2,170
- Notes: None

### IRENA capacity

- Raw/source rows inspected: 72,320
- Usable rows or selected series after mapping/filtering: 28,280
- Notes: Capacity converted from MW to GW.

### IRENA generation

- Raw/source rows inspected: 78,624
- Usable rows or selected series after mapping/filtering: 22,140
- Notes: Generation retained in GWh.

### EDGAR GHG

- Raw/source rows inspected: 638
- Usable rows or selected series after mapping/filtering: 1,960
- Notes: EDGAR units retained from workbook: Mt CO2eq, t CO2eq/capita, t CO2eq/kUSD.

### U.S. EIA International

- Raw/source rows inspected: 105,055
- Usable rows or selected series after mapping/filtering: 814
- Notes: Electricity converted from billion kWh to TWh; energy converted from quadrillion Btu to PJ.

## Descriptive Outlier Scan

Outliers were flagged descriptively using a broad 3x IQR rule. No observations were removed.

| variable_name | non_missing | min | p01 | median | p99 | max | iqr_outlier_count_3x |
| --- | --- | --- | --- | --- | --- | --- | --- |
| access_to_electricity_pct | 1935 | 4.2 | 10.234 | 100.0 | 100.0 | 100.0 | 153 |
| bioenergy_capacity_gw | 2020 | 0.0 | 0.0 | 0.01171 | 12.51394199999997 | 32.3 | 279 |
| bioenergy_generation_gwh | 1836 | 0.0 | 0.0 | 23.785 | 54588.20150000001 | 140100.0 | 283 |
| electricity_net_consumption_twh | 2020 | 0.0194 | 0.04349800000000001 | 9.9565 | 1742.3402963658154 | 9793.7030169 | 212 |
| electricity_net_generation_twh | 2020 | 0.003623952 | 0.04194796709 | 11.16958335 | 2038.6310408178763 | 10161.504461 | 208 |
| gdp_constant_2015_usd | 2065 | 36811936.0824587 | 190386015.16050753 | 27935083541.205 | 4602931195000.614 | 22568462768174.3 | 188 |
| gdp_per_capita_constant_2015_usd | 2065 | 254.402585226788 | 400.7780690974952 | 6440.82843092922 | 106808.32534310811 | 247170.219910657 | 61 |
| geothermal_capacity_gw | 2020 | 0.0 | 0.0 | 0.0 | 1.9281 | 2.725 | 278 |
| geothermal_generation_gwh | 1836 | 0.0 | 0.0 | 0.0 | 11061.051500000003 | 19499.88 | 229 |
| ghg_per_capita_t_co2eq_per_capita | 1960 | 0.53697515330055 | 0.5870542416331108 | 4.261887910258849 | 46.03627447293486 | 66.687436436794 | 53 |
| ghg_per_gdp_t_co2eq_per_kusd | 1950 | 0.023477918291028 | 0.05783167641829064 | 0.30115224597075996 | 2.077857669919918 | 5.3214417759972 | 51 |
| ghg_total_mt_co2eq | 1960 | 0.081414982065609 | 0.09968879421087742 | 34.470814910299495 | 4917.595224974889 | 15536.12168298 | 201 |
| hydropower_capacity_gw | 2020 | 0.0 | 0.0 | 0.24164000000000002 | 97.120563 | 377.26 | 216 |
| hydropower_generation_gwh | 1836 | 0.0 | 0.0 | 754.0 | 384342.95000000024 | 1322010.0 | 168 |
| population | 2170 | 9646.0 | 17749.08 | 6455846.5 | 334881883.09999985 | 1450935791.0 | 147 |
| renewable_capacity_gw | 2020 | 0.0 | 0.00076 | 0.8241 | 203.3967679999994 | 1817.95601 | 203 |
| renewable_generation_gwh | 1836 | 0.0 | 0.21400000000000005 | 1768.55 | 584740.5580000023 | 2842825.71 | 173 |
| solar_capacity_gw | 2020 | 0.0 | 0.0 | 0.038165 | 75.05019399999988 | 887.0998000000001 | 292 |
| solar_generation_gwh | 1836 | 0.0 | 0.0 | 39.05 | 76249.32600000074 | 583875.1100000001 | 261 |
| total_energy_consumption_pj | 2050 | 0.0 | 0.9537547143383323 | 193.0167704547947 | 39191.19243946444 | 179970.66262228257 | 216 |
| total_energy_production_pj | 2050 | 0.0 | 0.0 | 71.56059984209573 | 67777.46760332824 | 137956.21971384744 | 262 |
| wind_capacity_gw | 2020 | 0.0 | 0.0 | 0.0029 | 71.97736619999984 | 521.26571 | 331 |
| wind_generation_gwh | 1836 | 0.0 | 0.0 | 3.05 | 137585.40000000078 | 886550.5900000001 | 295 |
