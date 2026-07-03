# Repository Structure

This repository separates raw acquisition, intermediate preparation, final
analytics assets, documentation, and presentation layers.

| Path | Purpose |
|---|---|
| `data/raw/` | Immutable source downloads exactly as acquired. |
| `data/interim/` | Source-standardized files created after raw acquisition. |
| `data/processed/` | Final master, model input, and dashboard datasets. |
| `data/metadata/` | Source inventory, download logs, lineage, and variable catalog. |
| `data/quality/` | Validation reports, missing-value reports, and coverage reports. |
| `data/external/` | Reference files such as country-code tables and source licenses. |
| `src/configuration/` | Path and acquisition settings. |
| `src/download/` | Source-specific acquisition modules. |
| `src/metadata/` | Metadata template management. |
| `src/validation/` | Data foundation validation checks. |
| `src/utilities/` | Shared file and HTTP utilities. |
| `scripts/` | Thin command-line wrappers for project operations. |
| `notebooks/` | Reserved for later EDA and modeling notebooks. |
| `reports/` | Reserved for final reports. |
| `powerbi/` | Reserved for Power BI files. |
| `website/` | Reserved for storytelling website implementation. |
| `assets/` | Reserved for visual assets. |
| `docs/` | Project documentation. |

Raw, interim, processed, and generated quality outputs should not be committed
to version control unless explicitly approved. Metadata templates and source
inventory files are version-controlled.

