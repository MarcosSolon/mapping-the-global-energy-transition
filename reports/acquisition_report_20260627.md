# Data Acquisition Report

Generated at: 2026-06-27T03:24:43+00:00

## Status Summary

| Source | Status | Files | Notes |
|---|---|---:|---|
| World Bank | 🟢 fully automated | 5 |  |
| IRENA | 🟢 fully automated | 2 | Generation table latest available year is 2023 in the official IRENASTAT table. |
| EDGAR | 🟢 fully automated | 1 |  |
| U.S. EIA | 🟢 fully automated | 1 |  |

## Downloaded Files

### World Bank

- Dataset: WDI indicator NY.GDP.MKTP.KD
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_ny_gdp_mktp_kd_2015_2024_20260627.json`
- Source URL: https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.KD
- File size bytes: 920230
- SHA-256: `6bd2db37bc9376d41decfefc424a1b84eccfc2886d4712ca893813e1938bd7a3`
- Notes: 

- Dataset: WDI indicator NY.GDP.PCAP.KD
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_ny_gdp_pcap_kd_2015_2024_20260627.json`
- Source URL: https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.KD
- File size bytes: 949638
- SHA-256: `9ea0675d0e61c92a046c44b988e3a869056a847d12a96f25394d153ddc0c5626`
- Notes: 

- Dataset: WDI indicator SP.POP.TOTL
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_sp_pop_totl_2015_2024_20260627.json`
- Source URL: https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL
- File size bytes: 875609
- SHA-256: `e74a1be2208c6edebb3d90326bc2f1c9cbcfdac353b9082c18046b8ddf28a8c5`
- Notes: 

- Dataset: WDI indicator EG.ELC.ACCS.ZS
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_eg_elc_accs_zs_2015_2024_20260627.json`
- Source URL: https://api.worldbank.org/v2/country/all/indicator/EG.ELC.ACCS.ZS
- File size bytes: 936303
- SHA-256: `09e258ad1a4bfea78203a0e32a0008a462b9e4e3b5bc3352c86a9c9621df2224`
- Notes: 

- Dataset: Country metadata
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_country_metadata_20260627.json`
- Source URL: https://api.worldbank.org/v2/country
- File size bytes: 184317
- SHA-256: `bbfc8e134bcd5376d8bffe79dafce6a23aeae20eb515c256a72758a3aa898e19`
- Notes: 

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_ny_gdp_mktp_kd_2015_2024_20260627.json`: pass

- JSON records: 2660
- Expected years present: 2015-2024
- Country/economy count: 266
- No duplicate country-year-indicator records found.

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_ny_gdp_pcap_kd_2015_2024_20260627.json`: pass

- JSON records: 2660
- Expected years present: 2015-2024
- Country/economy count: 266
- No duplicate country-year-indicator records found.

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_sp_pop_totl_2015_2024_20260627.json`: pass

- JSON records: 2660
- Expected years present: 2015-2024
- Country/economy count: 266
- No duplicate country-year-indicator records found.

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_wdi_eg_elc_accs_zs_2015_2024_20260627.json`: pass

- JSON records: 2660
- Expected years present: 2015-2024
- Country/economy count: 266
- No duplicate country-year-indicator records found.

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/world_bank/world_bank_country_metadata_20260627.json`: pass

- Metadata records: 296

### IRENA

- Dataset: IRENASTAT electricity capacity by country technology grid year
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/irena/irena_irenastat_capacity_country_technology_2015_2024_20260627.csv`
- Source URL: https://pxweb.irena.org/api/v1/en/IRENASTAT/Power%20Capacity%20and%20Generation/Country_ELECCAP_2026_H1_v-PX%201.px
- File size bytes: 3665640
- SHA-256: `cfa405c270b70fee84a53cce130191d8aa4969e7665f86c94f45a192d557b51b`
- Notes: Renewable technology codes 0-15; grid connection all available codes; years 2015-2024.

- Dataset: IRENASTAT electricity generation by country technology data type grid year
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/irena/irena_irenastat_generation_country_technology_2015_2023_20260627.csv`
- Source URL: https://pxweb.irena.org/api/v1/en/IRENASTAT/Power%20Capacity%20and%20Generation/Country_ELECGEN_2025_H2_v-PX%201.px
- File size bytes: 6747122
- SHA-256: `af9bdaf5dbb5ef5e9086044347fa270c2cbe1046851eabc73f6b7fc5af6aab19`
- Notes: Renewable generation table currently provides years through 2023; renewable technology codes 0-12.

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/irena/irena_irenastat_capacity_country_technology_2015_2024_20260627.csv`: pass

- CSV rows: 72320
- CSV encoding: latin-1
- CSV columns: Country/area, Technology, Grid connection, Year, Electricity capacity statistics
- Expected years present: 2015-2024
- Country/area count: 226
- No duplicate logical rows found.

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/irena/irena_irenastat_generation_country_technology_2015_2023_20260627.csv`: pass

- CSV rows: 78624
- CSV encoding: latin-1
- CSV columns: Country/area, Technology, Data Type, Grid connection, Year, Electricity generation statistics
- Expected years present: 2015-2023
- Country/area count: 224
- No duplicate logical rows found.

Source note: Generation table latest available year is 2023 in the official IRENASTAT table.

### EDGAR

- Dataset: EDGAR GHG emissions
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/edgar/edgar_ghg_emissions_all_countries_1970_2024_20260627.xlsx`
- Source URL: https://edgar.jrc.ec.europa.eu/booklet/EDGAR_2025_GHG_booklet_2025.xlsx
- File size bytes: 4608243
- SHA-256: `8bd6b8a405b9c40548d8df11d06aaed8838d31acce1d4dee1cb858d7eade3597`
- Notes: 

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/edgar/edgar_ghg_emissions_all_countries_1970_2024_20260627.xlsx`: pass

- XLSX members: 19
- Workbook text contains expected EDGAR GHG/year terms.

### U.S. EIA

- Dataset: International energy bulk ZIP
- Status: success
- Path: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/eia/eia_international_energy_bulk_20260627.zip`
- Source URL: https://www.eia.gov/opendata/bulk/INTL.zip
- File size bytes: 25082246
- SHA-256: `32afe0130b1930f3f922d2df2c7f432c4b515197eefd790f03bbed22018cb2ed`
- Notes: 

Validation for `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/raw/eia/eia_international_energy_bulk_20260627.zip`: pass

- ZIP members: 1
- First ZIP member: INTL.txt
- ZIP structure is readable and contains machine-readable member(s).

## Repository Validation
