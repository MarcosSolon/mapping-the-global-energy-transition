# Mapping the Global Energy Transition

**A cluster-based analysis of renewable energy, electricity systems, emissions and economic development**

## Executive Summary

This project analyzes how 217 countries and economies are positioned in the global energy transition. Instead of ranking countries with a single score, it groups them into transition profiles using clustering methods applied to comparable indicators such as renewable electricity share, renewable technology mix, energy intensity, electricity consumption, emissions per capita and GDP per capita.

The final product combines a reproducible data pipeline, exploratory analysis, feature engineering, unsupervised learning, Power BI specification and a multilingual storytelling website. The project is designed as a professional data science publication for a technical and business-oriented audience.

## Key Findings

- The global energy transition is not one linear race. Countries with similar renewable shares may rely on very different electricity systems and technology mixes.
- Three transition profiles provide the clearest non-binary segmentation while preserving interpretability.
- High renewable electricity share is often associated with hydropower-dominant systems.
- Advanced renewable capacity leaders form a smaller profile with higher renewable capacity per person, stronger recent build-out and higher economic capacity.
- Some countries have solar-heavy renewable capacity but still show below-average renewable electricity share in the analytical anchor year.

## Methodology

The analytical workflow follows a reproducible, staged structure:

1. Official data acquisition from approved public sources.
2. Country identifier harmonization using ISO-3 and ISO-2 codes.
3. Master analytical dataset construction.
4. Exploratory data analysis and data quality assessment.
5. Business-oriented feature engineering focused on shares, intensity, per-capita indicators and technology mix.
6. Feature selection based on interpretability, coverage, variance and redundancy.
7. Standardization of selected clustering variables.
8. Hierarchical clustering for structure inspection.
9. K-Means clustering using the selected number of profiles.
10. Cluster validation using Silhouette Score, Davies-Bouldin Index and Calinski-Harabasz Index.
11. Cluster interpretation, reporting and storytelling website integration.

The model intentionally avoids raw country-size totals as clustering inputs. Absolute GDP, population, total electricity generation and total capacity are useful for context, but they would cause the clustering to separate countries mainly by scale rather than transition characteristics.

## Data Sources

Only official or approved public data sources are used:

- **IRENA**: renewable capacity and renewable generation by technology.
- **World Bank**: country metadata, population, GDP, GDP per capita and electricity access.
- **EDGAR**: greenhouse gas emissions and emissions-intensity indicators.
- **U.S. Energy Information Administration**: electricity generation, electricity consumption, energy production and energy consumption.

The final analytical website reads curated CSV outputs stored in `website/assets/data/`.

## Technologies Used

- Python 3.10+
- CSV and Parquet analytical outputs
- HTML
- CSS
- Vanilla JavaScript
- Plotly.js
- Power BI specification documents

The repository does not require a front-end framework. The storytelling website is static and can be served locally with Python's built-in HTTP server.

## Repository Structure

```text
config/             Project configuration templates
data/               Raw, interim, processed, metadata and quality data folders
docs/               Data acquisition and repository documentation
outputs/            Generated analytical outputs and supporting reports
powerbi/            Reserved folder for Power BI artifacts
reports/            Final methodological and analytical reports
scripts/            Command-line entry points for acquisition, ETL, EDA and clustering
src/                Modular Python source code
website/            Final multilingual storytelling website
README.md           Project publication README
requirements.txt    Python runtime note
```

## Installation

Clone the repository and enter the project folder:

```bash
git clone <repository-url>
cd <repository-folder>
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

The current runtime implementation uses the Python standard library. The `requirements.txt` file is kept to document the expected Python version and support future reproducible setup.

## Local Execution

Run the storytelling website locally:

```bash
cd website
python3 -m http.server 8010
```

Then open:

```text
http://127.0.0.1:8010/
```

Optional pipeline entry points are available in `scripts/` for reproducing the analytical assets:

```bash
python scripts/acquire_official_data.py
python scripts/build_master_dataset.py
python scripts/run_eda.py
python scripts/build_clustering_dataset.py
python scripts/run_clustering.py
```

## License

No open-source license has been added yet. Until a `LICENSE` file is included, the code, analysis, design and written content are provided for viewing only and all rights are reserved by the author.

Source datasets remain subject to the terms and licenses of their respective official providers.

## Author

**Marcos Solon**  
Data Analyst • BI Analyst • Data Scientist

- GitHub: [github.com/MarcosSolon](https://github.com/MarcosSolon)
- LinkedIn: [linkedin.com/in/marcos-solon-b6027a266](https://www.linkedin.com/in/marcos-solon-b6027a266/)
- Portfolio: [site-rouge-zeta.vercel.app](https://site-rouge-zeta.vercel.app)
- Email: [marcossollon@gmail.com](mailto:marcossollon@gmail.com)
