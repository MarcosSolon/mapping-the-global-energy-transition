# Naming Conventions

## Files

Use lowercase snake case for all project-generated files:

`<source>_<dataset>_<scope>_<year_range>_<YYYYMMDD>.<extension>`

Examples:

- `world_bank_wdi_ny_gdp_pcap_kd_2015_2024_20260627.json`
- `irena_renewable_capacity_generation_country_technology_2015_2024_20260627.csv`
- `edgar_ghg_emissions_all_countries_1970_2024_20260627.xlsx`
- `eia_international_energy_consumption_2015_2024_20260627.json`

## Folders

Folders use lowercase snake case where needed. Source folders use short,
stable source IDs:

- `irena`
- `world_bank`
- `edgar`
- `eia`

## Dataset Versions

Raw filenames must include the acquisition date. If the source provides a
formal version, capture it in metadata instead of encoding long version strings
in filenames.

## Source Preservation

Never rename or modify raw source files after acquisition. Any transformed file
belongs in `data/interim/` or `data/processed/`.

