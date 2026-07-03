# Versioning Rules

## Raw Data

Raw data is versioned by:

- Source name
- Dataset name
- Source release/version where available
- Download date
- Checksum

The raw folder is append-only. If a dataset is re-downloaded, save it as a new
dated file and record the event in `download_log.csv`.

## Metadata

Metadata files are version-controlled. Any change to source inventory, variable
definitions, or lineage rules should be reviewed before analysis begins.

## Processed Data

Processed datasets will be versioned later by pipeline run date and anchor
year. This repository milestone does not create processed analytical data.

