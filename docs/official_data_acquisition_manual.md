# Official Data Acquisition Manual

Project: Mapping the Global Energy Transition

Subtitle: A Machine Learning Analysis of How Countries Are Transitioning Toward Renewable Energy

Status: Final acquisition specification

Last verified: 2026-06-27

This document is the authoritative acquisition guide for the project. It freezes the official datasets, acquisition paths, expected files, variables, and immediate post-download checks. Later ETL, EDA, machine learning, Power BI, and storytelling work must use only the datasets specified here.

## Final Acquisition Decisions

| Decision | Final specification |
|---|---|
| Model anchor year | 2023 |
| Acquisition window | 2015-2024 |
| Minimum historical window for momentum metrics | 2018-2023 |
| Country key to create later | ISO-3 |
| Raw file policy | Preserve raw files exactly as downloaded |
| Excluded sources | Kaggle, unofficial mirrors, Energy Institute, Our World in Data, IEA direct paid/statutory datasets |
| Excluded EDGAR file | Separate `IEA-EDGAR fossil CO2 emissions` workbook is not part of the core build |
| Excluded EIA files | State Energy Data System, Annual Energy Outlook, International Energy Outlook projections, U.S.-only electricity datasets |

## Dataset 1: IRENA

### Dataset Name

Official dataset/access point: `IRENASTAT Online Data Query Tool`

Supporting official page: `Download Data (IRENASTAT)`

### Purpose

IRENA is the renewable energy backbone of the project. It provides country-level renewable installed capacity and renewable electricity generation by technology. These fields are required to distinguish countries with different transition pathways, such as hydro-heavy systems, solar-led systems, wind-led systems, and diversified renewable systems.

### Variables Required

Model variables:

| Required raw variable | Downstream use |
|---|---|
| Renewable electricity generation by country, year, and technology | Renewable electricity share and renewable generation mix |
| Renewable installed capacity by country, year, and technology | Renewable capacity per capita and renewable technology mix |
| Solar capacity | Solar share of renewable capacity |
| Wind capacity | Wind share of renewable capacity |
| Hydropower capacity | Hydro share of renewable capacity |
| Bioenergy capacity | Renewable technology mix and dashboard context |
| Geothermal capacity | Renewable technology mix and dashboard context |

Storytelling variables:

| Required raw variable | Use |
|---|---|
| Total renewable capacity | Country profile narrative |
| Renewable generation by technology | Technology-mix visuals |
| Five-year renewable capacity history | Transition momentum narrative |

Dashboard variables:

| Required raw variable | Use |
|---|---|
| Country/area | Filtering and map join after country mapping |
| Year | Time filter |
| Technology | Technology filter |
| Indicator/measure | Capacity vs generation filter |
| Unit | Unit validation |
| Value | Dashboard metric |

### Official Download Location

Website navigation:

1. Open `https://www.irena.org/Data`
2. Select `Downloads`
3. Select `IRENASTAT`
4. Open `IRENASTAT Online Data Query Tool`
5. Select country-level data for capacity and generation
6. Export the selected query as CSV

Alternative validation page:

1. Open `https://www.irena.org/Data`
2. Select `View data by topic`
3. Select `Capacity and Generation`
4. Select `Statistics Time Series`

### Preferred Format

CSV.

Reason: CSV is easiest to preserve as a raw flat file, compare between acquisitions, and validate with row-level checks. XLSX is acceptable only if the IRENASTAT export does not provide CSV for the selected query.

### Temporal Coverage

| Item | Specification |
|---|---|
| Recommended model year | 2023 |
| Required acquisition years | 2015-2024 |
| Fallback model year | 2022 only if 2023 is missing for more than 15% of countries after acquisition |
| Acceptable range | 2015-2024, no older years required |

Reasoning: 2023 aligns best with World Bank access-to-electricity coverage and gives enough history for five-year change metrics. 2024 is retained for dashboard context but is not the default model anchor.

### Geographic Coverage

Include:

- Sovereign countries available in IRENASTAT
- Country-level territories only if they have ISO mapping and sufficient coverage

Exclude later during country mapping:

- World
- Continents
- Regions
- Income groups
- Non-country aggregates

Special cases to review manually:

- Kosovo
- Taiwan
- Hong Kong
- Palestine
- Curacao and other territories
- Serbia/Montenegro historical naming if present

### Expected File Size

Approximately 1-10 MB depending on export width and selected technologies.

### Expected Columns

Expected logical structure:

| Column type | Expected label examples |
|---|---|
| Country | `Country`, `Country/Area`, `Area` |
| Year | `Year` or year columns such as `2015`, `2016`, ... |
| Technology | `Technology` |
| Indicator | `Indicator`, `Measure`, `Variable` |
| Unit | `Unit` |
| Value | `Value` |

If the export is wide with one column per year, keep it raw. Do not reshape during acquisition.

### Expected Units

| Variable | Expected unit |
|---|---|
| Installed renewable capacity | MW |
| Renewable electricity generation | GWh |
| Solar capacity | MW |
| Wind capacity | MW |
| Hydropower capacity | MW |
| Bioenergy capacity | MW |
| Geothermal capacity | MW |

### Required Transformations Later

- Country names to ISO-3
- Long/wide reshaping as needed
- MW to GW for executive display only
- MW to kW per capita for model features
- GWh to MWh or TWh for harmonized reporting
- Technology labels standardized to solar, wind, hydro, bioenergy, geothermal, total renewables

No transformations are performed during acquisition.

### Data Quality Checks Immediately After Download

- Confirm file opens with UTF-8 or documented encoding.
- Confirm all required years 2015-2024 are present.
- Confirm 2023 is present.
- Confirm capacity units are MW.
- Confirm generation units are GWh.
- Confirm required technologies are present: total renewables, solar, wind, hydropower, bioenergy, geothermal.
- Confirm country field is not blank.
- Confirm there are no duplicate rows for the same country, year, technology, indicator, and unit.
- Confirm aggregate regions are identifiable for later exclusion.
- Confirm negative capacity values do not appear.
- Confirm generation values are numeric or clearly missing.

### Destination Folder

`data/raw/irena/`

### Naming Convention

`irena_irenastat_capacity_generation_country_technology_2015_2024_<YYYYMMDD>.csv`

If XLSX is unavoidable:

`irena_irenastat_capacity_generation_country_technology_2015_2024_<YYYYMMDD>.xlsx`

## Dataset 2: World Bank

### Dataset Name

Official dataset: `World Development Indicators`

Official metadata support: `World Bank Countries API`

### Purpose

World Bank data provides the macroeconomic, demographic, electricity-access, and country-classification backbone. These fields support normalization, emissions intensity calculation, country filtering, and executive interpretation by region and income group.

### Variables Required

Model variables:

| Indicator code | Official indicator name | Downstream use |
|---|---|---|
| `NY.GDP.PCAP.KD` | GDP per capita (constant 2015 US$) | Model feature for economic capacity |
| `EG.ELC.ACCS.ZS` | Access to electricity (% of population) | Model feature for access maturity |
| `SP.POP.TOTL` | Population, total | Denominator for per-capita model features |
| `NY.GDP.MKTP.KD` | GDP (constant 2015 US$) | Denominator for GHG intensity by GDP |

Storytelling variables:

| Variable | Use |
|---|---|
| Country name | Display |
| Region | Narrative grouping |
| Income level | Context and segmentation interpretation |
| Population, total | Country scale context |
| GDP (constant 2015 US$) | Country scale context |

Dashboard variables:

| Variable | Use |
|---|---|
| ISO-3 country code from World Bank country metadata | Join key candidate |
| ISO-2 country code from World Bank country metadata | Reference key |
| Region | Dashboard filter |
| Income level | Dashboard filter |
| Year | Time filter |
| Indicator code and value | Metric display |

### Official Download Location

Preferred API acquisition:

1. Use the World Bank Indicators API.
2. Download each indicator separately with this exact pattern:
   `https://api.worldbank.org/v2/country/all/indicator/<INDICATOR_CODE>?format=json&per_page=20000&date=2015:2024`
3. Replace `<INDICATOR_CODE>` with:
   - `NY.GDP.MKTP.KD`
   - `NY.GDP.PCAP.KD`
   - `SP.POP.TOTL`
   - `EG.ELC.ACCS.ZS`
4. Download country metadata from:
   `https://api.worldbank.org/v2/country?format=json&per_page=400`

Website navigation for verification:

1. Open `https://datacatalog.worldbank.org/`
2. Search `World Development Indicators`
3. Open `World Development Indicators`
4. Use `API Service`, `CSV file`, or indicator pages for validation

### Preferred Format

API JSON.

Reason: the project needs only four selected indicators plus country metadata. The full WDI CSV ZIP is much larger and introduces unnecessary variables.

### Temporal Coverage

| Item | Specification |
|---|---|
| Recommended model year | 2023 |
| Required acquisition years | 2015-2024 |
| Fallback model year | 2022 only if 2023 value is unavailable for a required indicator |
| Acceptable range | 2015-2024 for GDP/population; 2015-2023 minimum for access to electricity |

Reasoning: GDP and population have 2024 coverage on current indicator pages, while access to electricity currently runs through 2023. The model anchor is therefore fixed at 2023.

### Geographic Coverage

Include:

- Countries and economies returned by World Bank API
- Region and income metadata returned by World Bank country endpoint

Exclude later:

- Aggregates such as `WLD`, regions, income groups, and lending groups
- Territories without reliable IRENA, EDGAR, and EIA coverage

Special cases to review manually:

- Kosovo
- Hong Kong SAR, China
- Macao SAR, China
- West Bank and Gaza
- Channel Islands
- Small island territories

### Expected File Size

Approximately 100 KB-2 MB per indicator JSON. Country metadata is expected to be below 1 MB.

### Expected Columns or Logical Structure

World Bank indicator JSON records should contain:

| Field | Meaning |
|---|---|
| `indicator.id` | Indicator code |
| `indicator.value` | Indicator name |
| `country.id` | World Bank country code |
| `country.value` | Country name |
| `countryiso3code` | ISO-3 code when available |
| `date` | Year |
| `value` | Numeric value |
| `unit` | Unit, often blank |
| `obs_status` | Observation status |
| `decimal` | Decimal precision metadata |

World Bank country metadata JSON should contain:

| Field | Meaning |
|---|---|
| `id` | World Bank code |
| `iso2Code` | ISO-2 code |
| `name` | Country/economy name |
| `region.value` | Region |
| `incomeLevel.value` | Income group |
| `lendingType.value` | Lending group |
| `capitalCity` | Capital city |
| `longitude` | Longitude |
| `latitude` | Latitude |

### Expected Units

| Indicator | Expected unit |
|---|---|
| `NY.GDP.MKTP.KD` | Constant 2015 US dollars |
| `NY.GDP.PCAP.KD` | Constant 2015 US dollars per person |
| `SP.POP.TOTL` | Persons |
| `EG.ELC.ACCS.ZS` | Percent of population |

### Required Transformations Later

- Country metadata to canonical ISO-3 country table
- Percent to decimal only if required for modeling
- GDP and population numeric casting
- Aggregate World Bank economies removed
- Missing 2024 access-to-electricity values ignored for model because model anchor is 2023

No transformations are performed during acquisition.

### Data Quality Checks Immediately After Download

- Confirm each of the four indicator files exists.
- Confirm country metadata file exists.
- Confirm JSON parses correctly.
- Confirm `countryiso3code` is populated for most countries.
- Confirm 2023 is present for all four selected indicators.
- Confirm 2018 and 2023 are present for momentum-supporting denominators.
- Confirm GDP and GDP per capita are non-negative.
- Confirm population values are positive.
- Confirm access-to-electricity values are between 0 and 100.
- Confirm aggregate rows are identifiable.
- Confirm no duplicate country-year-indicator records.

### Destination Folder

`data/raw/world_bank/`

### Naming Convention

| Indicator | Filename |
|---|---|
| `NY.GDP.MKTP.KD` | `world_bank_wdi_ny_gdp_mktp_kd_2015_2024_<YYYYMMDD>.json` |
| `NY.GDP.PCAP.KD` | `world_bank_wdi_ny_gdp_pcap_kd_2015_2024_<YYYYMMDD>.json` |
| `SP.POP.TOTL` | `world_bank_wdi_sp_pop_totl_2015_2024_<YYYYMMDD>.json` |
| `EG.ELC.ACCS.ZS` | `world_bank_wdi_eg_elc_accs_zs_2015_2024_<YYYYMMDD>.json` |
| Country metadata | `world_bank_country_metadata_<YYYYMMDD>.json` |

## Dataset 3: EDGAR

### Dataset Name

Official dataset: `EDGAR GHG emissions`

Official report page: `GHG emissions of all world countries - 2025 report`

### Purpose

EDGAR provides the emissions backbone. It is required to identify carbon-intensive economies, low-emission economies, and countries whose renewable transition is not yet reflected in emissions intensity.

### Variables Required

Model variables:

| Required raw variable | Downstream use |
|---|---|
| GHG total emissions | GHG emissions per capita |
| GHG per capita emissions | Model feature if directly used from EDGAR |
| GHG per GDP emissions | Model feature for carbon intensity |

Storytelling variables:

| Required raw variable | Use |
|---|---|
| GHG total emissions | Global emissions context |
| GHG per capita emissions | Country comparison |
| GHG per GDP emissions | Economy intensity comparison |
| 1990, 2000, 2015, 2020, 2023, 2024 reference years if included | Historical narrative |

Dashboard variables:

| Required raw variable | Use |
|---|---|
| Country/entity | Country filter and mapping |
| Year | Time filter |
| Indicator | Emissions metric filter |
| Unit | Unit validation |
| Value | Dashboard metric |

### Official Download Location

Website navigation:

1. Open `https://edgar.jrc.ec.europa.eu/`
2. Select `CO2 and GHG emissions report`
3. Select `2025 Report`
4. Open `GHG emissions of all world countries - 2025 report`
5. Go to `Data Download`
6. Download `EDGAR GHG emissions`

Do not download `IEA-EDGAR fossil CO2 emissions` for the core project.

### Preferred Format

XLSX.

Reason: the official report page provides `EDGAR GHG emissions` as an XLSX workbook. The workbook is small enough to preserve as raw source data and contains the country-level emissions indicators needed for the project.

### Temporal Coverage

| Item | Specification |
|---|---|
| Recommended model year | 2023 |
| Required acquisition years | 2015-2024 if workbook provides annual series |
| Required report reference years | 1990, 2000, 2005, 2015, 2020, 2023, 2024 |
| Fallback model year | 2022 only if country-level 2023 data is unavailable in the workbook |
| Acceptable range | 1970-2024 as provided by EDGAR 2025 |

Reasoning: EDGAR 2025 covers emissions through 2024, but 2023 remains the model anchor to align with World Bank access-to-electricity coverage.

### Geographic Coverage

Include:

- Country/entity rows from EDGAR that can be mapped to ISO-3
- Countries and territories only if they can be reconciled with the project country spine

Exclude later:

- `GLOBAL TOTAL`
- `EU27`
- `International Aviation`
- `International Shipping`
- Unmapped territories

Special EDGAR cases requiring manual mapping:

- `France and Monaco`
- `Italy, San Marino and the Holy See`
- `Israel and Palestine, State of`
- `Myanmar/Burma`
- `North Korea`
- `Viet Nam`
- `Cote d'Ivoire`
- `Congo` vs `Democratic Republic of the Congo`

### Expected File Size

Approximately 4.5 MB for the `EDGAR GHG emissions` XLSX file.

### Expected Columns or Logical Structure

Expected workbook structure:

| Structure | Expected content |
|---|---|
| Country/entity field | Country, territory, or aggregate name |
| Year fields | Annual years or key years |
| Indicator fields/sheets | GHG total, GHG per capita, GHG per GDP; may also contain gas and sector tables |
| Unit fields/notes | Metric units and CO2-equivalent units |

Expected report table fields:

| Field | Meaning |
|---|---|
| `Country` | EDGAR country/entity |
| `1990`, `2000`, `2005`, `2015`, `2020`, `2023`, `2024` | Key-year emissions values |
| `2024 %` | Share of world total |

### Expected Units

| Variable | Expected unit |
|---|---|
| GHG total emissions | Mton CO2eq |
| GHG per capita emissions | tCO2eq/person or kgCO2eq/person, as specified in workbook |
| GHG per GDP emissions | kgCO2eq per unit of GDP, as specified in workbook |
| CO2 total emissions if present but not core | Mton CO2 |

### Required Transformations Later

- Country/entity names to ISO-3
- Aggregate rows excluded
- Mton CO2eq to tCO2eq where needed
- Per-capita and per-GDP units standardized after confirming workbook units
- Wide years to long country-year format if workbook is wide
- Combined entities either mapped using explicit documented rules or excluded

No transformations are performed during acquisition.

### Data Quality Checks Immediately After Download

- Confirm workbook opens.
- Confirm file is the `EDGAR GHG emissions` XLSX, not the fossil CO2-only workbook.
- Confirm 2023 and 2024 are present.
- Confirm GHG total, GHG per capita, and GHG per GDP indicators are present.
- Confirm units are visible in workbook sheet names, headers, or notes.
- Confirm `GLOBAL TOTAL`, `EU27`, `International Aviation`, and `International Shipping` are identifiable.
- Confirm country/entity names are readable and encoding preserves accents.
- Confirm numeric fields parse as numbers.
- Confirm no duplicate country/entity rows inside the same indicator table.
- Confirm negative emissions are reviewed, not automatically removed.

### Destination Folder

`data/raw/edgar/`

### Naming Convention

`edgar_ghg_emissions_all_countries_1970_2024_<YYYYMMDD>.xlsx`

## Dataset 4: U.S. Energy Information Administration

### Dataset Name

Official dataset: `International energy`

Official access page: `API Dashboard`

### Purpose

EIA provides broader energy-system metrics that IRENA does not fully cover. It is required for total electricity generation, electricity consumption, total energy consumption, production, and energy dependency measures.

### Variables Required

Model variables:

| Required raw variable | Downstream use |
|---|---|
| Total electricity generation | Denominator for renewable electricity share |
| Electricity net consumption or total electricity consumption | Electricity consumption per capita |
| Total primary energy consumption | Energy consumption per capita |
| Total primary energy production | Net energy import dependency proxy |

Storytelling variables:

| Required raw variable | Use |
|---|---|
| Total electricity generation | Power-system scale |
| Total electricity consumption | Demand maturity |
| Total primary energy consumption | Energy intensity context |
| Total primary energy production | Energy independence context |

Dashboard variables:

| Required raw variable | Use |
|---|---|
| Country/region code | Join and filtering |
| Country/region name | Display |
| Period | Time filter |
| Product | Energy product filter |
| Activity | Generation, consumption, production filter |
| Unit | Unit validation |
| Value | Metric display |

### Official Download Location

Preferred bulk acquisition:

1. Open `https://www.eia.gov/opendata/`
2. Select `API`
3. Select `Browse the API`
4. Open `International energy`
5. In the `API Bulk File Downloads` section, select `International`

Preferred API browser location:

1. Open `https://www.eia.gov/opendata/browser/international`
2. Use the `International energy` API browser
3. Export or query annual country-level series for the required variables

The bulk file is preferred for reproducibility because it captures the complete International source snapshot and avoids later ambiguity about API facets.

### Preferred Format

ZIP from EIA API Bulk File Downloads.

Reason: the International bulk file is an official EIA Open Data artifact and includes the series metadata needed to identify annual country-level energy and electricity records. API JSON exports are acceptable only if the exact same required variables and years are downloaded and logged.

### Temporal Coverage

| Item | Specification |
|---|---|
| Recommended model year | 2023 |
| Required acquisition years | 2015-2024 where available |
| Fallback model year | 2022 only if 2023 coverage is materially incomplete for electricity or energy consumption |
| Acceptable range | 2015-2024 for acquisition; 2018-2023 minimum for final model support |

Reasoning: EIA series update schedules vary by product and country. The project acquires 2015-2024 but uses 2023 as the model anchor to align with the rest of the data architecture.

### Geographic Coverage

Include:

- Country-level international records
- EIA country/region entities that can be mapped to ISO-3

Exclude later:

- World
- OECD and regional aggregates
- Continents
- Income or economic groups if present
- Bunkers or international transport categories if present
- U.S. state-level records

Special cases to review manually:

- Former country names
- Territories and dependencies
- EIA regional groupings
- Country names that differ from ISO naming

### Expected File Size

Approximately tens of MB as a compressed ZIP. EIA currently lists the International bulk category with roughly 24,000 series.

### Expected Columns or Logical Structure

Bulk/API logical structure should include either a series-based format or row-based API format.

Expected series-based fields:

| Field | Meaning |
|---|---|
| `series_id` | EIA series identifier |
| `name` | Series description |
| `units` | Unit |
| `f` or `frequency` | Frequency |
| `data` | Period-value pairs |

Expected row-based API fields:

| Field | Meaning |
|---|---|
| `period` | Year or date |
| `countryRegionId` | EIA country/region code |
| `countryRegionName` | EIA country/region name |
| `productId` | Energy product code |
| `productName` | Energy product name |
| `activityId` | Activity code |
| `activityName` | Activity name |
| `unit` | Unit |
| `value` | Numeric value |

### Expected Units

| Variable | Expected unit |
|---|---|
| Total electricity generation | billion kWh or million kWh, depending on series |
| Electricity net/total consumption | billion kWh or million kWh, depending on series |
| Total primary energy consumption | quadrillion Btu or trillion Btu |
| Total primary energy production | quadrillion Btu or trillion Btu |

### Required Transformations Later

- EIA country names/codes to ISO-3
- Annual frequency only
- Electricity units standardized to GWh or MWh
- Energy units standardized to GJ or PJ
- Country-level records retained; aggregate regions removed
- Series metadata used to select exact activity/product combinations
- Net energy dependency calculated later from production and consumption

No transformations are performed during acquisition.

### Data Quality Checks Immediately After Download

- Confirm ZIP opens and contains machine-readable data.
- Confirm International dataset, not IEO projections or U.S.-only electricity data.
- Confirm annual records exist.
- Confirm required years 2015-2024 are present where available.
- Confirm 2023 is present for total electricity generation and total primary energy consumption.
- Confirm units are present for every selected series.
- Confirm country/region names are not blank.
- Confirm aggregate regions are identifiable.
- Confirm no duplicate country-year-product-activity records after selecting annual records.
- Confirm values parse as numeric.
- Confirm electricity generation and consumption are non-negative.
- Confirm primary energy consumption and production are non-negative.

### Destination Folder

`data/raw/eia/`

### Naming Convention

Preferred bulk file:

`eia_international_energy_bulk_<YYYYMMDD>.zip`

If API JSON exports are used instead of the bulk file, use:

| Variable group | Filename |
|---|---|
| Electricity generation | `eia_international_electricity_generation_2015_2024_<YYYYMMDD>.json` |
| Electricity consumption | `eia_international_electricity_consumption_2015_2024_<YYYYMMDD>.json` |
| Primary energy consumption | `eia_international_primary_energy_consumption_2015_2024_<YYYYMMDD>.json` |
| Primary energy production | `eia_international_primary_energy_production_2015_2024_<YYYYMMDD>.json` |

## Required Metadata Recording

After each download, create or update a row in:

`data/metadata/extraction_log/download_log.csv`

Required fields:

- `download_id`
- `source`
- `dataset`
- `source_url`
- `access_method`
- `download_started_at_utc`
- `download_completed_at_utc`
- `status`
- `raw_file_path`
- `file_size_bytes`
- `checksum_sha256`
- `notes`

Do not proceed to ETL until every selected raw file is present and logged.

## Complete Download Checklist

World Bank:

- [ ] `World Development Indicators` indicator `NY.GDP.MKTP.KD` downloaded
- [ ] `World Development Indicators` indicator `NY.GDP.PCAP.KD` downloaded
- [ ] `World Development Indicators` indicator `SP.POP.TOTL` downloaded
- [ ] `World Development Indicators` indicator `EG.ELC.ACCS.ZS` downloaded
- [ ] `World Bank Countries API` metadata downloaded

IRENA:

- [ ] `IRENASTAT Online Data Query Tool` capacity and generation export downloaded
- [ ] Required technologies included: total renewables, solar, wind, hydropower, bioenergy, geothermal
- [ ] Required years included: 2015-2024

EDGAR:

- [ ] `EDGAR GHG emissions` XLSX downloaded
- [ ] Separate `IEA-EDGAR fossil CO2 emissions` workbook not used for core build
- [ ] 2023 and 2024 emissions data present

EIA:

- [ ] `International energy` bulk ZIP downloaded, or approved equivalent API JSON exports downloaded
- [ ] Annual country-level electricity generation data present
- [ ] Annual country-level electricity consumption data present
- [ ] Annual country-level primary energy consumption data present
- [ ] Annual country-level primary energy production data present

Repository placement:

- [ ] IRENA file stored in `data/raw/irena/`
- [ ] World Bank files stored in `data/raw/world_bank/`
- [ ] EDGAR file stored in `data/raw/edgar/`
- [ ] EIA file stored in `data/raw/eia/`

Metadata and validation:

- [ ] `download_log.csv` updated for every file
- [ ] Source URL recorded for every file
- [ ] License/reuse note recorded for every file
- [ ] File size recorded for every file
- [ ] Checksum recorded for every file
- [ ] Folder validation completed
- [ ] Duplicate filename check completed
- [ ] Unsupported format check completed
- [ ] Dataset-specific quality checks completed

## Official References

- IRENA Data: `https://www.irena.org/Data`
- IRENASTAT: `https://www.irena.org/Data/Downloads/IRENASTAT`
- IRENA Capacity and Generation Statistics Time Series: `https://www.irena.org/Data/View-data-by-topic/Capacity-and-Generation/Statistics-Time-Series`
- World Bank World Development Indicators catalog: `https://datacatalog.worldbank.org/search/dataset/0037712/world-development-indicators`
- World Bank Indicators API documentation: `https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation`
- EDGAR 2025 report: `https://edgar.jrc.ec.europa.eu/report_2025`
- EDGAR terms: `https://edgar.jrc.ec.europa.eu/terms`
- EIA International data: `https://www.eia.gov/international/data/world`
- EIA Open Data: `https://www.eia.gov/opendata/`
- EIA API browser, International: `https://www.eia.gov/opendata/browser/international`
- EIA Copyright and Reuse: `https://www.eia.gov/about/copyrights_reuse.php`
