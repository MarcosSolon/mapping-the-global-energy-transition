# Manual Download Procedures

Some official sources do not provide a stable public API route suitable for
safe automated acquisition in this repository. Those datasets must be downloaded
manually and placed in the correct raw folder.

## IRENASTAT

1. Open https://www.irena.org/Data/Downloads/IRENASTAT.
2. Launch the IRENASTAT Online Data Query Tool.
3. Select country-level renewable capacity and electricity generation data.
4. Include at least years `2015-2024`.
5. Include the required technology breakdown:
   - total renewables
   - solar
   - wind
   - hydropower
   - bioenergy
   - geothermal
6. Export as CSV or XLSX.
7. Save in `data/raw/irena/`.
8. Use the filename:
   `irena_renewable_capacity_generation_country_technology_2015_2024_<YYYYMMDD>.csv`

Do not edit country names, technology labels, or units in the raw file.

## EDGAR

1. Open https://edgar.jrc.ec.europa.eu/report_2025.
2. Download the official `EDGAR GHG emissions` XLSX file from the Data Download section.
3. Save in `data/raw/edgar/`.
4. Use the filename:
   `edgar_ghg_emissions_all_countries_1970_2024_<YYYYMMDD>.xlsx`
5. If fossil CO2 is required separately, download the `IEA-EDGAR fossil CO2 emissions` XLSX and save it as:
   `edgar_iea_fossil_co2_all_countries_1970_2024_<YYYYMMDD>.xlsx`

Before publication, confirm citation and reuse language for EDGAR and any IEA
component data.

## Manual Download Logging

After each manual download, add one row to:

`data/metadata/extraction_log/download_log.csv`

Required fields include source, dataset, source URL, method, completion time,
raw file path, checksum, and notes.

