# Data Acquisition Workflow

This milestone only acquires and organizes official source data. It does not
perform EDA, cleaning, feature engineering, modeling, dashboarding, or
storytelling implementation.

## 1. Prepare Environment

1. Use Python 3.10 or newer.
2. Copy `.env.example` to `.env` if environment overrides are needed.
3. Set `EIA_API_KEY` if using EIA API routes that require registration.

## 2. Acquire All Approved Official Data

Run:

```bash
python scripts/acquire_official_data.py
```

This command downloads all approved raw datasets from World Bank, IRENA, EDGAR,
and U.S. EIA; calculates file checksums; appends download-log records; validates
raw-file structure; and writes the acquisition report.

## 3. Create Metadata Templates

Run:

```bash
python scripts/create_metadata_templates.py
```

Use `--overwrite` only when intentionally resetting empty template files.

## 4. Validate Repository Structure

Run:

```bash
python scripts/validate_data_foundation.py
```

Use `--verbose` to print successful checks as well.

## 5. Download World Bank Data Individually

Run:

```bash
python scripts/download_world_bank.py --all-default-indicators --include-country-metadata
```

Optional year override:

```bash
python scripts/download_world_bank.py --all-default-indicators --start-year 2015 --end-year 2024
```

## 6. Download EIA Data Individually

EIA routes and facets vary by series. After the final International Energy
Statistics series are selected, record the approved query in
`config/eia_queries.template.csv`, then run:

```bash
python scripts/download_eia.py --route <route> --frequency annual --data value --start 2015 --end 2024 --output-name <query_name>
```

Facet filters can be passed repeatedly:

```bash
python scripts/download_eia.py --route <route> --frequency annual --data value --facet <facet_key>=<facet_value> --output-name <query_name>
```

## 7. Manual Fallbacks

Print manual instructions:

```bash
python scripts/show_manual_download_instructions.py all
```

Manual downloads should be used only if the automated official route fails for
that specific source. Follow the procedures in `docs/manual_downloads.md`.

## 8. Post-Download Validation

After acquiring data, rerun:

```bash
python scripts/validate_data_foundation.py
```

Resolve failures before any downstream analysis begins.
