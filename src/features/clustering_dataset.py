"""Create the clustering-ready analytical dataset.

This module reads the validated master dataset and produces an anchor-year
feature matrix for unsupervised learning preparation. It does not rebuild ETL,
download data, scale variables, normalize variables, reduce dimensionality, or perform
clustering.
"""

from __future__ import annotations

import math
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from src.configuration import paths
from src.utilities.files import utc_timestamp


PROJECT_ROOT = paths.PROJECT_ROOT
LOCAL_DEPS = PROJECT_ROOT / "work" / "python_deps"
if LOCAL_DEPS.exists() and str(LOCAL_DEPS) not in sys.path:
    sys.path.insert(0, str(LOCAL_DEPS))


ANCHOR_YEAR = 2023
GROWTH_BASELINE_YEAR = 2018
HIGH_CORRELATION_THRESHOLD = 0.90

MASTER_PARQUET = paths.PROCESSED_DATA_DIR / "master_dataset.parquet"
MASTER_CSV = paths.PROCESSED_DATA_DIR / "master_dataset.csv"

CLUSTERING_CSV = paths.PROCESSED_DATA_DIR / "clustering_dataset.csv"
CLUSTERING_PARQUET = paths.PROCESSED_DATA_DIR / "clustering_dataset.parquet"

REPORTS_DIR = PROJECT_ROOT / "reports"
OUTPUTS_DIR = PROJECT_ROOT / "outputs" / "features"
WEBSITE_DATA_DIR = PROJECT_ROOT / "website" / "assets" / "data"

METADATA_COLUMNS = [
    "iso3",
    "iso2",
    "country_name",
    "region",
    "income_group",
    "lending_type",
    "year",
]

RAW_SIZE_FEATURES = {
    "gdp_constant_2015_usd",
    "population",
    "renewable_capacity_gw",
    "renewable_generation_gwh",
    "electricity_net_generation_twh",
    "electricity_net_consumption_twh",
    "total_energy_consumption_pj",
    "total_energy_production_pj",
    "ghg_total_mt_co2eq",
    "solar_capacity_gw",
    "wind_capacity_gw",
    "hydropower_capacity_gw",
    "bioenergy_capacity_gw",
    "geothermal_capacity_gw",
    "solar_generation_gwh",
    "wind_generation_gwh",
    "hydropower_generation_gwh",
    "bioenergy_generation_gwh",
    "geothermal_generation_gwh",
}


@dataclass(frozen=True)
class FeatureSpec:
    """Business and technical metadata for one candidate feature."""

    name: str
    category: str
    definition: str
    formula: str
    source_variables: tuple[str, ...]
    unit: str
    candidate_type: str
    status: str
    business_rationale: str
    selection_reason: str


def safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Divide only where the denominator is finite and positive."""
    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")
    result = numerator / denominator.where(denominator.gt(0))
    return result.replace([np.inf, -np.inf], np.nan)


def load_master_dataset() -> tuple[pd.DataFrame, Path]:
    """Load the validated master dataset, preferring Parquet."""
    if MASTER_PARQUET.exists():
        try:
            import pyarrow.parquet as pq

            table = pq.read_table(MASTER_PARQUET)
            return table.to_pandas(), MASTER_PARQUET
        except Exception:
            if not MASTER_CSV.exists():
                raise
    if MASTER_CSV.exists():
        return pd.read_csv(MASTER_CSV), MASTER_CSV
    raise FileNotFoundError("No validated master dataset found in data/processed.")


def required_input_columns() -> set[str]:
    columns = set(METADATA_COLUMNS)
    columns.update(
        {
            "access_to_electricity_pct",
            "bioenergy_capacity_gw",
            "bioenergy_generation_gwh",
            "electricity_net_consumption_twh",
            "electricity_net_generation_twh",
            "gdp_constant_2015_usd",
            "gdp_per_capita_constant_2015_usd",
            "geothermal_capacity_gw",
            "geothermal_generation_gwh",
            "ghg_per_capita_t_co2eq_per_capita",
            "ghg_per_gdp_t_co2eq_per_kusd",
            "ghg_total_mt_co2eq",
            "hydropower_capacity_gw",
            "hydropower_generation_gwh",
            "population",
            "renewable_capacity_gw",
            "renewable_generation_gwh",
            "solar_capacity_gw",
            "solar_generation_gwh",
            "total_energy_consumption_pj",
            "total_energy_production_pj",
            "wind_capacity_gw",
            "wind_generation_gwh",
        }
    )
    return columns


def validate_master_inputs(df: pd.DataFrame) -> None:
    """Validate that the master dataset has the columns and grain required."""
    missing = sorted(required_input_columns().difference(df.columns))
    if missing:
        raise ValueError(f"Master dataset is missing required columns: {missing}")
    if df.duplicated(["iso3", "year"]).any():
        raise ValueError("Master dataset contains duplicated iso3-year records.")
    if ANCHOR_YEAR not in set(df["year"].dropna().astype(int)):
        raise ValueError(f"Anchor year {ANCHOR_YEAR} is not present in the master dataset.")


def pct_share(part: pd.Series, whole: pd.Series) -> pd.Series:
    return safe_divide(part, whole) * 100


def bounded_pct_share(
    part: pd.Series,
    whole: pd.Series,
    lower: float = 0.0,
    upper: float = 100.0,
    tolerance: float = 0.5,
) -> pd.Series:
    """Return a mathematically valid percentage share.

    Small rounding drift is corrected. Values outside the valid range beyond
    the tolerance are set to missing in the derived feature only.
    """
    raw = pct_share(part, whole)
    valid = raw.between(lower, upper)
    near_lower = raw.ge(lower - tolerance) & raw.lt(lower)
    near_upper = raw.gt(upper) & raw.le(upper + tolerance)
    bounded = raw.where(valid | near_lower | near_upper)
    bounded = bounded.mask(near_lower, lower)
    bounded = bounded.mask(near_upper, upper)
    return bounded.replace([np.inf, -np.inf], np.nan)


def build_feature_frame(master: pd.DataFrame) -> pd.DataFrame:
    """Engineer all candidate features at the analytical anchor year."""
    anchor = master.loc[master["year"].eq(ANCHOR_YEAR)].copy()
    anchor = anchor.sort_values("iso3").reset_index(drop=True)

    features = anchor[METADATA_COLUMNS].copy()

    # Direct contextual features retained because they are already comparable.
    direct_columns = [
        "access_to_electricity_pct",
        "gdp_per_capita_constant_2015_usd",
        "ghg_per_capita_t_co2eq_per_capita",
        "ghg_per_gdp_t_co2eq_per_kusd",
    ]
    for column in direct_columns:
        features[column] = pd.to_numeric(anchor[column], errors="coerce")

    population_millions = safe_divide(anchor["population"], pd.Series(1_000_000, index=anchor.index))
    gdp_billions = safe_divide(anchor["gdp_constant_2015_usd"], pd.Series(1_000_000_000, index=anchor.index))
    electricity_generation_gwh = pd.to_numeric(anchor["electricity_net_generation_twh"], errors="coerce") * 1_000
    electricity_consumption_kwh = pd.to_numeric(anchor["electricity_net_consumption_twh"], errors="coerce") * 1_000_000_000
    electricity_generation_kwh = pd.to_numeric(anchor["electricity_net_generation_twh"], errors="coerce") * 1_000_000_000
    renewable_generation_kwh = pd.to_numeric(anchor["renewable_generation_gwh"], errors="coerce") * 1_000_000
    energy_consumption_gj = pd.to_numeric(anchor["total_energy_consumption_pj"], errors="coerce") * 1_000_000
    energy_production_gj = pd.to_numeric(anchor["total_energy_production_pj"], errors="coerce") * 1_000_000
    energy_consumption_mj = pd.to_numeric(anchor["total_energy_consumption_pj"], errors="coerce") * 1_000_000_000

    renewable_capacity_mw = pd.to_numeric(anchor["renewable_capacity_gw"], errors="coerce") * 1_000
    features["renewable_capacity_per_million_people_mw"] = safe_divide(
        renewable_capacity_mw, population_millions
    )
    features["renewable_capacity_per_billion_gdp_mw"] = safe_divide(
        renewable_capacity_mw, gdp_billions
    )
    features["renewable_generation_per_capita_kwh"] = safe_divide(
        renewable_generation_kwh, anchor["population"]
    )
    features["renewable_generation_per_billion_gdp_gwh"] = safe_divide(
        anchor["renewable_generation_gwh"], gdp_billions
    )
    features["renewable_electricity_share_pct"] = bounded_pct_share(
        anchor["renewable_generation_gwh"], electricity_generation_gwh
    )

    features["solar_share_of_renewable_capacity_pct"] = bounded_pct_share(
        anchor["solar_capacity_gw"], anchor["renewable_capacity_gw"]
    )
    features["wind_share_of_renewable_capacity_pct"] = bounded_pct_share(
        anchor["wind_capacity_gw"], anchor["renewable_capacity_gw"]
    )
    features["hydropower_share_of_renewable_capacity_pct"] = bounded_pct_share(
        anchor["hydropower_capacity_gw"], anchor["renewable_capacity_gw"]
    )
    features["bioenergy_share_of_renewable_capacity_pct"] = bounded_pct_share(
        anchor["bioenergy_capacity_gw"], anchor["renewable_capacity_gw"]
    )
    features["geothermal_share_of_renewable_capacity_pct"] = bounded_pct_share(
        anchor["geothermal_capacity_gw"], anchor["renewable_capacity_gw"]
    )
    features["bioenergy_geothermal_share_of_renewable_capacity_pct"] = bounded_pct_share(
        pd.to_numeric(anchor["bioenergy_capacity_gw"], errors="coerce")
        + pd.to_numeric(anchor["geothermal_capacity_gw"], errors="coerce"),
        anchor["renewable_capacity_gw"],
    )
    features["non_hydro_renewable_capacity_share_pct"] = bounded_pct_share(
        pd.to_numeric(anchor["solar_capacity_gw"], errors="coerce")
        + pd.to_numeric(anchor["wind_capacity_gw"], errors="coerce")
        + pd.to_numeric(anchor["bioenergy_capacity_gw"], errors="coerce")
        + pd.to_numeric(anchor["geothermal_capacity_gw"], errors="coerce"),
        anchor["renewable_capacity_gw"],
    )

    features["solar_share_of_renewable_generation_pct"] = bounded_pct_share(
        anchor["solar_generation_gwh"], anchor["renewable_generation_gwh"]
    )
    features["wind_share_of_renewable_generation_pct"] = bounded_pct_share(
        anchor["wind_generation_gwh"], anchor["renewable_generation_gwh"]
    )
    features["hydropower_share_of_renewable_generation_pct"] = bounded_pct_share(
        anchor["hydropower_generation_gwh"], anchor["renewable_generation_gwh"]
    )
    features["bioenergy_geothermal_share_of_renewable_generation_pct"] = bounded_pct_share(
        pd.to_numeric(anchor["bioenergy_generation_gwh"], errors="coerce")
        + pd.to_numeric(anchor["geothermal_generation_gwh"], errors="coerce"),
        anchor["renewable_generation_gwh"],
    )

    baseline = master.loc[master["year"].eq(GROWTH_BASELINE_YEAR), ["iso3", "renewable_capacity_gw"]]
    baseline = baseline.rename(columns={"renewable_capacity_gw": "renewable_capacity_gw_baseline"})
    growth = anchor[["iso3", "renewable_capacity_gw", "population"]].merge(
        baseline, on="iso3", how="left", validate="one_to_one"
    )
    capacity_additions_mw = (
        pd.to_numeric(growth["renewable_capacity_gw"], errors="coerce")
        - pd.to_numeric(growth["renewable_capacity_gw_baseline"], errors="coerce")
    ) * 1_000
    features["renewable_capacity_additions_2018_2023_mw_per_million_people"] = safe_divide(
        capacity_additions_mw, population_millions
    )
    features["renewable_capacity_growth_2018_2023_pct"] = safe_divide(
        pd.to_numeric(growth["renewable_capacity_gw"], errors="coerce")
        - pd.to_numeric(growth["renewable_capacity_gw_baseline"], errors="coerce"),
        pd.to_numeric(growth["renewable_capacity_gw_baseline"], errors="coerce"),
    ) * 100

    features["electricity_consumption_per_capita_kwh"] = safe_divide(
        electricity_consumption_kwh, anchor["population"]
    )
    features["electricity_generation_per_capita_kwh"] = safe_divide(
        electricity_generation_kwh, anchor["population"]
    )
    features["total_energy_consumption_per_capita_gj"] = safe_divide(
        energy_consumption_gj, anchor["population"]
    )
    features["energy_production_per_capita_gj"] = safe_divide(
        energy_production_gj, anchor["population"]
    )
    features["total_energy_intensity_of_gdp_mj_per_usd"] = safe_divide(
        energy_consumption_mj, anchor["gdp_constant_2015_usd"]
    )
    features["energy_self_sufficiency_ratio"] = safe_divide(
        anchor["total_energy_production_pj"], anchor["total_energy_consumption_pj"]
    )
    features["net_energy_import_dependency_pct"] = (
        safe_divide(
            pd.to_numeric(anchor["total_energy_consumption_pj"], errors="coerce")
            - pd.to_numeric(anchor["total_energy_production_pj"], errors="coerce"),
            anchor["total_energy_consumption_pj"],
        )
        * 100
    )

    # Raw totals are retained in the candidate diagnostics so exclusions are
    # explicit, but they are never written to the final clustering matrix.
    for column in sorted(RAW_SIZE_FEATURES):
        features[column] = pd.to_numeric(anchor[column], errors="coerce")

    return features


def feature_specs() -> list[FeatureSpec]:
    """Return the audited candidate feature specification."""
    selected = "selected"
    excluded = "excluded"
    return [
        FeatureSpec(
            "access_to_electricity_pct",
            "Development context",
            "Population share with access to electricity.",
            "Direct from master_dataset.",
            ("access_to_electricity_pct",),
            "percent, 0-100",
            "direct",
            selected,
            "Separates countries with basic energy access gaps from countries already operating mature electricity systems.",
            "Selected because it is highly interpretable, has strong coverage, and captures transition readiness.",
        ),
        FeatureSpec(
            "gdp_per_capita_constant_2015_usd",
            "Economic context",
            "Economic output per person in constant 2015 US dollars.",
            "Direct from master_dataset.",
            ("gdp_per_capita_constant_2015_usd",),
            "constant 2015 USD/person",
            "direct",
            selected,
            "Controls for national income level without allowing total GDP to dominate the clustering.",
            "Selected as the primary economic development context variable.",
        ),
        FeatureSpec(
            "renewable_capacity_per_million_people_mw",
            "Renewable scale intensity",
            "Installed renewable power capacity relative to population.",
            "(renewable_capacity_gw * 1,000) / (population / 1,000,000)",
            ("renewable_capacity_gw", "population"),
            "MW per million people",
            "engineered",
            selected,
            "Measures how much renewable infrastructure exists relative to the size of the population served.",
            "Selected because it replaces raw installed capacity with a comparable intensity metric.",
        ),
        FeatureSpec(
            "renewable_capacity_per_billion_gdp_mw",
            "Renewable economic intensity",
            "Installed renewable power capacity relative to economic output.",
            "(renewable_capacity_gw * 1,000) / (gdp_constant_2015_usd / 1,000,000,000)",
            ("renewable_capacity_gw", "gdp_constant_2015_usd"),
            "MW per billion constant 2015 USD",
            "engineered",
            selected,
            "Highlights renewable infrastructure depth relative to economic scale.",
            "Selected to capture renewable build-out intensity from an investment/economic perspective.",
        ),
        FeatureSpec(
            "renewable_generation_per_capita_kwh",
            "Renewable output intensity",
            "Annual renewable electricity generation per person.",
            "(renewable_generation_gwh * 1,000,000) / population",
            ("renewable_generation_gwh", "population"),
            "kWh/person/year",
            "engineered",
            selected,
            "Distinguishes countries where renewable assets translate into meaningful renewable electricity output.",
            "Selected because generation intensity complements capacity intensity.",
        ),
        FeatureSpec(
            "renewable_electricity_share_pct",
            "Electricity transition",
            "Renewable electricity generation as a share of total net electricity generation.",
            "renewable_generation_gwh / (electricity_net_generation_twh * 1,000) * 100",
            ("renewable_generation_gwh", "electricity_net_generation_twh"),
            "percent",
            "engineered",
            selected,
            "Directly measures the renewable share of national electricity supply.",
            "Selected as the clearest high-level transition outcome metric.",
        ),
        FeatureSpec(
            "solar_share_of_renewable_capacity_pct",
            "Technology mix",
            "Solar capacity share of total renewable capacity.",
            "solar_capacity_gw / renewable_capacity_gw * 100",
            ("solar_capacity_gw", "renewable_capacity_gw"),
            "percent",
            "engineered",
            selected,
            "Identifies countries leaning into solar-led renewable portfolios.",
            "Selected because technology mix is central to meaningful transition profiles.",
        ),
        FeatureSpec(
            "wind_share_of_renewable_capacity_pct",
            "Technology mix",
            "Wind capacity share of total renewable capacity.",
            "wind_capacity_gw / renewable_capacity_gw * 100",
            ("wind_capacity_gw", "renewable_capacity_gw"),
            "percent",
            "engineered",
            selected,
            "Identifies countries leaning into wind-led renewable portfolios.",
            "Selected because it captures a distinct technology strategy from solar and hydro.",
        ),
        FeatureSpec(
            "hydropower_share_of_renewable_capacity_pct",
            "Technology mix",
            "Hydropower capacity share of total renewable capacity.",
            "hydropower_capacity_gw / renewable_capacity_gw * 100",
            ("hydropower_capacity_gw", "renewable_capacity_gw"),
            "percent",
            "engineered",
            selected,
            "Separates hydro-established systems from newer solar/wind-led transition pathways.",
            "Selected because hydro dominance is one of the most interpretable global energy-transition profiles.",
        ),
        FeatureSpec(
            "bioenergy_geothermal_share_of_renewable_capacity_pct",
            "Technology mix",
            "Combined bioenergy and geothermal capacity share of total renewable capacity.",
            "(bioenergy_capacity_gw + geothermal_capacity_gw) / renewable_capacity_gw * 100",
            ("bioenergy_capacity_gw", "geothermal_capacity_gw", "renewable_capacity_gw"),
            "percent",
            "engineered",
            selected,
            "Captures smaller dispatchable or resource-specific renewable technologies without over-fragmenting the model.",
            "Selected as a compact alternative to sparse individual bioenergy and geothermal shares.",
        ),
        FeatureSpec(
            "renewable_capacity_additions_2018_2023_mw_per_million_people",
            "Transition momentum",
            "Five-year renewable capacity additions relative to population.",
            "((renewable_capacity_gw_2023 - renewable_capacity_gw_2018) * 1,000) / (population_2023 / 1,000,000)",
            ("renewable_capacity_gw", "population"),
            "MW added per million people",
            "engineered",
            selected,
            "Measures recent transition momentum without rewarding countries solely for historical legacy capacity.",
            "Selected instead of percentage growth because it is less distorted by very small 2018 baselines.",
        ),
        FeatureSpec(
            "electricity_consumption_per_capita_kwh",
            "Electricity demand intensity",
            "Annual net electricity consumption per person.",
            "(electricity_net_consumption_twh * 1,000,000,000) / population",
            ("electricity_net_consumption_twh", "population"),
            "kWh/person/year",
            "engineered",
            selected,
            "Represents electricity demand maturity and electrification intensity.",
            "Selected over generation per capita because consumption is more directly tied to end-use energy needs.",
        ),
        FeatureSpec(
            "total_energy_consumption_per_capita_gj",
            "Energy demand intensity",
            "Annual total energy consumption per person.",
            "(total_energy_consumption_pj * 1,000,000) / population",
            ("total_energy_consumption_pj", "population"),
            "GJ/person/year",
            "engineered",
            selected,
            "Captures broader energy demand intensity beyond electricity alone.",
            "Selected because countries can have similar renewable electricity shares but very different total energy footprints.",
        ),
        FeatureSpec(
            "total_energy_intensity_of_gdp_mj_per_usd",
            "Energy efficiency",
            "Total energy consumption per unit of economic output.",
            "(total_energy_consumption_pj * 1,000,000,000) / gdp_constant_2015_usd",
            ("total_energy_consumption_pj", "gdp_constant_2015_usd"),
            "MJ per constant 2015 USD",
            "engineered",
            selected,
            "Provides an economy-level energy efficiency signal.",
            "Selected because it adds an efficiency dimension not captured by per-capita energy use.",
        ),
        FeatureSpec(
            "net_energy_import_dependency_pct",
            "Energy security",
            "Net energy import dependency proxy based on production and consumption.",
            "(total_energy_consumption_pj - total_energy_production_pj) / total_energy_consumption_pj * 100",
            ("total_energy_consumption_pj", "total_energy_production_pj"),
            "percent of total energy consumption; negative values indicate net exporters",
            "engineered",
            selected,
            "Distinguishes import-dependent systems from self-sufficient or export-oriented energy economies.",
            "Selected over self-sufficiency ratio because the import-dependency framing is more intuitive for business interpretation.",
        ),
        FeatureSpec(
            "ghg_per_capita_t_co2eq_per_capita",
            "Emissions intensity",
            "Greenhouse gas emissions per person.",
            "Direct from master_dataset.",
            ("ghg_per_capita_t_co2eq_per_capita",),
            "t CO2eq/person/year",
            "direct",
            selected,
            "Connects transition profiles to the emissions footprint experienced at a population level.",
            "Selected because it is comparable across countries and already validated in the master dataset.",
        ),
        FeatureSpec(
            "ghg_per_gdp_t_co2eq_per_kusd",
            "Emissions efficiency",
            "Greenhouse gas emissions per unit of economic output.",
            "Direct from master_dataset.",
            ("ghg_per_gdp_t_co2eq_per_kusd",),
            "t CO2eq per thousand constant USD/year",
            "direct",
            selected,
            "Captures carbon intensity of economic activity.",
            "Selected because it adds a decarbonization-efficiency lens distinct from per-capita emissions.",
        ),
        FeatureSpec(
            "renewable_generation_per_billion_gdp_gwh",
            "Renewable economic output intensity",
            "Renewable electricity generation relative to economic output.",
            "renewable_generation_gwh / (gdp_constant_2015_usd / 1,000,000,000)",
            ("renewable_generation_gwh", "gdp_constant_2015_usd"),
            "GWh per billion constant 2015 USD",
            "engineered",
            excluded,
            "Could show renewable output depth relative to the economy.",
            "Excluded to reduce redundancy with renewable capacity per GDP, renewable generation per capita, and renewable share.",
        ),
        FeatureSpec(
            "renewable_capacity_growth_2018_2023_pct",
            "Transition momentum",
            "Five-year percentage growth in installed renewable capacity.",
            "(renewable_capacity_gw_2023 - renewable_capacity_gw_2018) / renewable_capacity_gw_2018 * 100",
            ("renewable_capacity_gw",),
            "percent",
            "engineered",
            excluded,
            "Could highlight fast-growing renewable systems.",
            "Excluded from the final matrix because very small 2018 baselines create unstable percentage growth values.",
        ),
        FeatureSpec(
            "non_hydro_renewable_capacity_share_pct",
            "Technology mix",
            "Solar, wind, bioenergy, and geothermal capacity share of renewable capacity.",
            "(solar_capacity_gw + wind_capacity_gw + bioenergy_capacity_gw + geothermal_capacity_gw) / renewable_capacity_gw * 100",
            ("solar_capacity_gw", "wind_capacity_gw", "bioenergy_capacity_gw", "geothermal_capacity_gw", "renewable_capacity_gw"),
            "percent",
            "engineered",
            excluded,
            "Summarizes modern non-hydro renewable penetration.",
            "Excluded because it is nearly the complement of hydropower share and duplicates selected technology-mix variables.",
        ),
        FeatureSpec(
            "bioenergy_share_of_renewable_capacity_pct",
            "Technology mix",
            "Bioenergy capacity share of total renewable capacity.",
            "bioenergy_capacity_gw / renewable_capacity_gw * 100",
            ("bioenergy_capacity_gw", "renewable_capacity_gw"),
            "percent",
            "engineered",
            excluded,
            "Could identify bioenergy-specialized systems.",
            "Excluded because the combined bioenergy/geothermal share is more stable and avoids over-fragmenting small technologies.",
        ),
        FeatureSpec(
            "geothermal_share_of_renewable_capacity_pct",
            "Technology mix",
            "Geothermal capacity share of total renewable capacity.",
            "geothermal_capacity_gw / renewable_capacity_gw * 100",
            ("geothermal_capacity_gw", "renewable_capacity_gw"),
            "percent",
            "engineered",
            excluded,
            "Could identify geothermal-specialized systems.",
            "Excluded because geothermal is geographically sparse and better represented in a combined small-technology share.",
        ),
        FeatureSpec(
            "solar_share_of_renewable_generation_pct",
            "Technology mix",
            "Solar generation share of renewable electricity generation.",
            "solar_generation_gwh / renewable_generation_gwh * 100",
            ("solar_generation_gwh", "renewable_generation_gwh"),
            "percent",
            "engineered",
            excluded,
            "Could show operational solar contribution.",
            "Excluded because capacity mix has better coverage and cleaner strategic interpretation for clustering.",
        ),
        FeatureSpec(
            "wind_share_of_renewable_generation_pct",
            "Technology mix",
            "Wind generation share of renewable electricity generation.",
            "wind_generation_gwh / renewable_generation_gwh * 100",
            ("wind_generation_gwh", "renewable_generation_gwh"),
            "percent",
            "engineered",
            excluded,
            "Could show operational wind contribution.",
            "Excluded because capacity mix has better coverage and cleaner strategic interpretation for clustering.",
        ),
        FeatureSpec(
            "hydropower_share_of_renewable_generation_pct",
            "Technology mix",
            "Hydropower generation share of renewable electricity generation.",
            "hydropower_generation_gwh / renewable_generation_gwh * 100",
            ("hydropower_generation_gwh", "renewable_generation_gwh"),
            "percent",
            "engineered",
            excluded,
            "Could show hydro's operational contribution.",
            "Excluded because it overlaps with hydropower capacity share and renewable electricity share.",
        ),
        FeatureSpec(
            "bioenergy_geothermal_share_of_renewable_generation_pct",
            "Technology mix",
            "Bioenergy and geothermal generation share of renewable electricity generation.",
            "(bioenergy_generation_gwh + geothermal_generation_gwh) / renewable_generation_gwh * 100",
            ("bioenergy_generation_gwh", "geothermal_generation_gwh", "renewable_generation_gwh"),
            "percent",
            "engineered",
            excluded,
            "Could show dispatchable renewable generation contribution.",
            "Excluded because generation coverage is weaker and the selected capacity share already captures this strategic dimension.",
        ),
        FeatureSpec(
            "electricity_generation_per_capita_kwh",
            "Electricity supply intensity",
            "Annual net electricity generation per person.",
            "(electricity_net_generation_twh * 1,000,000,000) / population",
            ("electricity_net_generation_twh", "population"),
            "kWh/person/year",
            "engineered",
            excluded,
            "Could measure electricity supply intensity.",
            "Excluded because it is highly redundant with electricity consumption per capita in the EDA correlation structure.",
        ),
        FeatureSpec(
            "energy_production_per_capita_gj",
            "Energy supply intensity",
            "Annual total energy production per person.",
            "(total_energy_production_pj * 1,000,000) / population",
            ("total_energy_production_pj", "population"),
            "GJ/person/year",
            "engineered",
            excluded,
            "Could identify resource-intensive producers.",
            "Excluded because net energy import dependency captures the relevant business concept with less size-intensity overlap.",
        ),
        FeatureSpec(
            "energy_self_sufficiency_ratio",
            "Energy security",
            "Total energy production divided by total energy consumption.",
            "total_energy_production_pj / total_energy_consumption_pj",
            ("total_energy_production_pj", "total_energy_consumption_pj"),
            "ratio",
            "engineered",
            excluded,
            "Could identify self-sufficient energy systems.",
            "Excluded because it is algebraically redundant with net energy import dependency.",
        ),
        *raw_exclusion_specs(),
    ]


def raw_exclusion_specs() -> list[FeatureSpec]:
    """Return explicit exclusion specs for raw size-dominated variables."""
    labels = {
        "gdp_constant_2015_usd": ("Economic scale", "Total GDP in constant 2015 US dollars.", "constant 2015 USD"),
        "population": ("Demographic scale", "Total population.", "persons"),
        "renewable_capacity_gw": ("Renewable scale", "Total installed renewable capacity.", "GW"),
        "renewable_generation_gwh": ("Renewable scale", "Total renewable electricity generation.", "GWh"),
        "electricity_net_generation_twh": ("Electricity scale", "Total net electricity generation.", "TWh"),
        "electricity_net_consumption_twh": ("Electricity scale", "Total net electricity consumption.", "TWh"),
        "total_energy_consumption_pj": ("Energy scale", "Total energy consumption.", "PJ"),
        "total_energy_production_pj": ("Energy scale", "Total energy production.", "PJ"),
        "ghg_total_mt_co2eq": ("Emissions scale", "Total greenhouse gas emissions.", "Mt CO2eq/year"),
        "solar_capacity_gw": ("Technology scale", "Installed solar capacity.", "GW"),
        "wind_capacity_gw": ("Technology scale", "Installed wind capacity.", "GW"),
        "hydropower_capacity_gw": ("Technology scale", "Installed hydropower capacity.", "GW"),
        "bioenergy_capacity_gw": ("Technology scale", "Installed bioenergy capacity.", "GW"),
        "geothermal_capacity_gw": ("Technology scale", "Installed geothermal capacity.", "GW"),
        "solar_generation_gwh": ("Technology scale", "Solar electricity generation.", "GWh"),
        "wind_generation_gwh": ("Technology scale", "Wind electricity generation.", "GWh"),
        "hydropower_generation_gwh": ("Technology scale", "Hydropower electricity generation.", "GWh"),
        "bioenergy_generation_gwh": ("Technology scale", "Bioenergy electricity generation.", "GWh"),
        "geothermal_generation_gwh": ("Technology scale", "Geothermal electricity generation.", "GWh"),
    }
    specs: list[FeatureSpec] = []
    for name, (category, definition, unit) in labels.items():
        specs.append(
            FeatureSpec(
                name=name,
                category=category,
                definition=definition,
                formula="Direct from master_dataset.",
                source_variables=(name,),
                unit=unit,
                candidate_type="raw_total",
                status="excluded",
                business_rationale="Useful for reporting context but not appropriate as a clustering input.",
                selection_reason="Excluded because EDA showed raw country-size variables are skewed, outlier-heavy, and would cluster countries by scale rather than transition profile.",
            )
        )
    return specs


def specs_frame(specs: list[FeatureSpec]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "feature_name": spec.name,
                "category": spec.category,
                "definition": spec.definition,
                "formula": spec.formula,
                "source_variables": "; ".join(spec.source_variables),
                "unit": spec.unit,
                "candidate_type": spec.candidate_type,
                "selection_status": spec.status,
                "business_rationale": spec.business_rationale,
                "selection_reason": spec.selection_reason,
            }
            for spec in specs
        ]
    )


def summarize_candidates(candidate_df: pd.DataFrame, specs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, spec in specs.iterrows():
        name = spec["feature_name"]
        series = pd.to_numeric(candidate_df[name], errors="coerce")
        non_missing = series.dropna()
        rows.append(
            {
                "feature_name": name,
                "missing_pct": round(float(series.isna().mean() * 100), 4),
                "coverage_pct": round(float(series.notna().mean() * 100), 4),
                "unique_values": int(non_missing.nunique()),
                "mean": float(non_missing.mean()) if not non_missing.empty else np.nan,
                "median": float(non_missing.median()) if not non_missing.empty else np.nan,
                "std": float(non_missing.std(ddof=1)) if len(non_missing) > 1 else np.nan,
                "variance": float(non_missing.var(ddof=1)) if len(non_missing) > 1 else np.nan,
                "min": float(non_missing.min()) if not non_missing.empty else np.nan,
                "max": float(non_missing.max()) if not non_missing.empty else np.nan,
                "dynamic_range": float(non_missing.max() - non_missing.min()) if not non_missing.empty else np.nan,
            }
        )
    summary = pd.DataFrame(rows)
    return specs.merge(summary, on="feature_name", how="left")


def correlation_diagnostics(candidate_df: pd.DataFrame, candidate_columns: Iterable[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    columns = [column for column in candidate_columns if column in candidate_df.columns]
    corr = candidate_df[columns].corr(method="pearson")
    pairs = []
    for i, left in enumerate(columns):
        for right in columns[i + 1 :]:
            value = corr.loc[left, right]
            if pd.notna(value):
                pairs.append(
                    {
                        "feature_1": left,
                        "feature_2": right,
                        "pearson_correlation": float(value),
                        "abs_pearson_correlation": abs(float(value)),
                    }
                )
    pair_df = pd.DataFrame(pairs)
    if not pair_df.empty:
        pair_df = pair_df.sort_values("abs_pearson_correlation", ascending=False).reset_index(drop=True)
    return corr, pair_df


def add_selection_diagnostics(candidate_summary: pd.DataFrame, correlation_pairs: pd.DataFrame) -> pd.DataFrame:
    selected = candidate_summary.loc[
        candidate_summary["selection_status"].eq("selected"), "feature_name"
    ].tolist()
    diagnostics = []
    for feature in candidate_summary["feature_name"]:
        relevant = correlation_pairs[
            (
                correlation_pairs["feature_1"].eq(feature)
                & correlation_pairs["feature_2"].isin(selected)
            )
            | (
                correlation_pairs["feature_2"].eq(feature)
                & correlation_pairs["feature_1"].isin(selected)
            )
        ].copy()
        if relevant.empty:
            diagnostics.append(
                {
                    "feature_name": feature,
                    "max_abs_correlation_with_selected": np.nan,
                    "most_correlated_selected_feature": "",
                    "high_correlation_with_selected": False,
                }
            )
            continue
        top = relevant.sort_values("abs_pearson_correlation", ascending=False).iloc[0]
        other = top["feature_2"] if top["feature_1"] == feature else top["feature_1"]
        diagnostics.append(
            {
                "feature_name": feature,
                "max_abs_correlation_with_selected": round(float(top["abs_pearson_correlation"]), 6),
                "most_correlated_selected_feature": other,
                "high_correlation_with_selected": bool(
                    top["abs_pearson_correlation"] > HIGH_CORRELATION_THRESHOLD
                ),
            }
        )
    return candidate_summary.merge(pd.DataFrame(diagnostics), on="feature_name", how="left")


def validate_outputs(clustering: pd.DataFrame, selected_features: list[str]) -> list[str]:
    messages = []
    if clustering.duplicated(["iso3", "year"]).any():
        raise ValueError("Clustering dataset contains duplicated iso3-year records.")
    messages.append("No duplicated iso3-year records in clustering dataset.")

    if not clustering["year"].eq(ANCHOR_YEAR).all():
        raise ValueError(f"Clustering dataset contains years outside {ANCHOR_YEAR}.")
    messages.append(f"All records are anchored to analytical year {ANCHOR_YEAR}.")

    missing_selected = [feature for feature in selected_features if feature not in clustering.columns]
    if missing_selected:
        raise ValueError(f"Selected features missing from clustering dataset: {missing_selected}")
    messages.append("All selected features are present in clustering dataset.")

    raw_selected = sorted(set(selected_features).intersection(RAW_SIZE_FEATURES))
    if raw_selected:
        raise ValueError(f"Raw size-dominated variables were selected unexpectedly: {raw_selected}")
    messages.append("No raw size-dominated variables are included as clustering features.")

    all_null = [feature for feature in selected_features if clustering[feature].isna().all()]
    if all_null:
        raise ValueError(f"Selected features are entirely missing: {all_null}")
    messages.append("No selected feature is entirely missing.")

    if clustering[selected_features].select_dtypes(include=[np.number]).shape[1] != len(selected_features):
        raise ValueError("All selected clustering features must be numeric.")
    messages.append("All selected clustering features are numeric and unscaled.")
    return messages


def markdown_table(df: pd.DataFrame, columns: list[str], max_rows: int | None = None) -> str:
    display = df.loc[:, columns].copy()
    if max_rows is not None:
        display = display.head(max_rows)
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"
    rows = []
    for _, row in display.iterrows():
        cells = []
        for column in columns:
            value = row[column]
            if isinstance(value, float):
                if math.isnan(value):
                    text = ""
                elif abs(value) >= 1_000_000:
                    text = f"{value:.4e}"
                else:
                    text = f"{value:.4f}"
            else:
                text = "" if pd.isna(value) else str(value)
            text = text.replace("|", "\\|")
            cells.append(text)
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join([header, separator, *rows])


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_parquet(path: Path, frame: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    import pyarrow as pa
    import pyarrow.parquet as pq

    table = pa.Table.from_pandas(frame, preserve_index=False)
    pq.write_table(table, path)


def generate_feature_engineering_report(
    input_path: Path,
    candidate_summary: pd.DataFrame,
    selected_summary: pd.DataFrame,
    validation_messages: list[str],
) -> str:
    engineered_count = int(candidate_summary["candidate_type"].eq("engineered").sum())
    selected_count = int(candidate_summary["selection_status"].eq("selected").sum())
    excluded_count = int(candidate_summary["selection_status"].eq("excluded").sum())
    missing = selected_summary.sort_values("missing_pct", ascending=False)
    lines = [
        "# Feature Engineering Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Scope",
        "",
        "This milestone transforms the validated master dataset into a clustering-ready anchor-year dataset. It does not rebuild ETL, download data, impute values, scale variables, normalize variables, reduce dimensionality, or perform clustering.",
        "",
        "## Input",
        "",
        f"- Source dataset: `{input_path}`",
        f"- Analytical anchor year: {ANCHOR_YEAR}",
        f"- Historical baseline for growth features: {GROWTH_BASELINE_YEAR}",
        "",
        "## Output",
        "",
        f"- Clustering CSV: `{CLUSTERING_CSV}`",
        f"- Clustering Parquet: `{CLUSTERING_PARQUET}`",
        "",
        "## Feature Engineering Summary",
        "",
        f"- Candidate features evaluated: {len(candidate_summary)}",
        f"- Engineered candidate features: {engineered_count}",
        f"- Selected clustering features: {selected_count}",
        f"- Excluded features: {excluded_count}",
        "",
        "## Methodological Rationale",
        "",
        "The feature engineering strategy is designed to compare countries and economies of very different sizes. Raw totals such as total GDP, total population, total renewable capacity and total electricity generation are excluded from the clustering feature matrix because they primarily measure country scale. They remain useful for reporting context, but they would distort unsupervised distance calculations.",
        "",
        "Selected features are organized around six analytical concepts: transition readiness, economic context, renewable infrastructure intensity, renewable technology mix, energy demand/security and emissions intensity. This structure keeps the clustering model interpretable for business users while preserving enough dimensions to distinguish different transition profiles.",
        "",
        "Percentage features are retained in 0-100 form at this stage. They are not manually transformed before clustering because scaling is handled explicitly in the modeling stage. Per-capita and per-GDP features are retained in natural units for auditability and later standardized before distance-based modeling.",
        "",
        "## Selected Features",
        "",
        markdown_table(
            selected_summary,
            [
                "feature_name",
                "category",
                "unit",
                "missing_pct",
                "coverage_pct",
                "business_rationale",
            ],
        ),
        "",
        "## Highest Missingness Among Selected Features",
        "",
        markdown_table(
            missing,
            ["feature_name", "missing_pct", "coverage_pct", "selection_reason"],
            max_rows=10,
        ),
        "",
        "## Validation Results",
        "",
        *[f"- {message}" for message in validation_messages],
        "",
        "## Important Notes",
        "",
        "- Missing values are preserved for the modeling phase; no imputation was performed.",
        "- Feature values remain in their natural units; no standardization or normalization was performed.",
        "- Percentage-share features are constrained to mathematically valid 0-100 ranges; values outside that range after a small rounding tolerance are set to missing in the derived feature only.",
        "- Raw country-size variables are excluded from the clustering feature matrix but remain available in the master dataset for reporting context.",
        "- The feature set prioritizes transparent country comparison over automatic dimensionality reduction or exhaustive feature subset search.",
    ]
    return "\n".join(lines) + "\n"


def generate_feature_selection_report(
    candidate_summary: pd.DataFrame,
    selected_summary: pd.DataFrame,
    excluded_summary: pd.DataFrame,
    selected_corr_pairs: pd.DataFrame,
) -> str:
    exclusion_counts = excluded_summary["candidate_type"].value_counts().reset_index()
    exclusion_counts.columns = ["candidate_type", "excluded_count"]
    high_corr_selected = selected_corr_pairs[
        selected_corr_pairs["abs_pearson_correlation"].gt(HIGH_CORRELATION_THRESHOLD)
    ]
    lines = [
        "# Feature Selection Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Selection Principles",
        "",
        "- Prioritize intensity, share, mix, efficiency, per-capita, and momentum indicators.",
        "- Avoid raw country-size totals because EDA showed they are skewed and scale-dominated.",
        "- Avoid redundant variables unless they represent clearly different business concepts.",
        "- Preserve interpretability over mathematical complexity.",
        "",
        "## Selection Summary",
        "",
        f"- Candidate features evaluated: {len(candidate_summary)}",
        f"- Selected features: {len(selected_summary)}",
        f"- Excluded features: {len(excluded_summary)}",
        f"- Selected feature pairs with |Pearson correlation| > {HIGH_CORRELATION_THRESHOLD:.2f}: {len(high_corr_selected)}",
        "",
        "## Selected Feature Dictionary",
        "",
        markdown_table(
            selected_summary,
            [
                "feature_name",
                "definition",
                "formula",
                "source_variables",
                "unit",
                "missing_pct",
                "selection_reason",
            ],
        ),
        "",
        "## Excluded Features",
        "",
        markdown_table(
            excluded_summary,
            [
                "feature_name",
                "candidate_type",
                "missing_pct",
                "max_abs_correlation_with_selected",
                "most_correlated_selected_feature",
                "selection_reason",
            ],
        ),
        "",
        "## Exclusion Profile",
        "",
        markdown_table(exclusion_counts, ["candidate_type", "excluded_count"]),
        "",
        "## High Correlation Review Among Selected Features",
        "",
    ]
    if high_corr_selected.empty:
        lines.append("No selected feature pairs exceed the high-correlation threshold.")
    else:
        lines.append(
            markdown_table(
                high_corr_selected,
                ["feature_1", "feature_2", "pearson_correlation", "abs_pearson_correlation"],
            )
        )
        lines.extend(
            [
                "",
                "These pairs should be reviewed before modeling. They are retained only when the business concepts are meaningfully distinct and the retained combination improves profile explainability.",
            ]
        )
    lines.extend(
        [
            "",
            "## Remaining Limitations",
            "",
            "- The final matrix still contains missing values because imputation belongs to the modeling-preparation phase.",
            "- Percentage shares can be undefined when a country has no renewable capacity or no reported renewable generation.",
            "- Cross-source percentage shares that exceed valid mathematical bounds are treated as missing in the derived feature and documented through coverage metrics.",
            "- Growth metrics depend on both 2018 and 2023 reporting availability.",
            "- Some EIA-derived energy security metrics are proxies based on production and consumption rather than full trade-balance accounting.",
            "- Feature selection prioritizes interpretability and country comparability. It is not an exhaustive optimization over every possible unsupervised feature subset.",
        ]
    )
    return "\n".join(lines) + "\n"


def save_artifacts(
    clustering: pd.DataFrame,
    candidate_summary: pd.DataFrame,
    selected_summary: pd.DataFrame,
    excluded_summary: pd.DataFrame,
    feature_dictionary: pd.DataFrame,
    feature_engineering_report: str,
    feature_selection_report: str,
) -> None:
    paths.PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    clustering.to_csv(CLUSTERING_CSV, index=False)
    write_parquet(CLUSTERING_PARQUET, clustering)

    output_clustering_csv = OUTPUTS_DIR / "clustering_dataset.csv"
    output_clustering_parquet = OUTPUTS_DIR / "clustering_dataset.parquet"
    clustering.to_csv(output_clustering_csv, index=False)
    shutil.copy2(CLUSTERING_PARQUET, output_clustering_parquet)

    candidate_summary.to_csv(OUTPUTS_DIR / "candidate_features.csv", index=False)
    selected_summary.to_csv(OUTPUTS_DIR / "selected_features.csv", index=False)
    excluded_summary.to_csv(OUTPUTS_DIR / "excluded_features.csv", index=False)
    feature_dictionary.to_csv(OUTPUTS_DIR / "feature_dictionary.csv", index=False)

    WEBSITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    selected_summary.to_csv(WEBSITE_DATA_DIR / "selected_features.csv", index=False)

    write_text(REPORTS_DIR / "feature_engineering_report.md", feature_engineering_report)
    write_text(REPORTS_DIR / "feature_selection_report.md", feature_selection_report)
    write_text(OUTPUTS_DIR / "feature_engineering_report.md", feature_engineering_report)
    write_text(OUTPUTS_DIR / "feature_selection_report.md", feature_selection_report)


def main() -> int:
    master, input_path = load_master_dataset()
    validate_master_inputs(master)

    feature_frame = build_feature_frame(master)
    specs = feature_specs()
    specs_df = specs_frame(specs)
    missing_specs = sorted(set(specs_df["feature_name"]).difference(feature_frame.columns))
    if missing_specs:
        raise ValueError(f"Feature specifications were not engineered: {missing_specs}")

    candidate_summary = summarize_candidates(feature_frame, specs_df)
    candidate_columns = candidate_summary["feature_name"].tolist()
    _, correlation_pairs = correlation_diagnostics(feature_frame, candidate_columns)
    candidate_summary = add_selection_diagnostics(candidate_summary, correlation_pairs)

    selected_features = candidate_summary.loc[
        candidate_summary["selection_status"].eq("selected"), "feature_name"
    ].tolist()
    selected_corr_pairs = correlation_pairs[
        correlation_pairs["feature_1"].isin(selected_features)
        & correlation_pairs["feature_2"].isin(selected_features)
    ].copy()

    clustering = feature_frame[METADATA_COLUMNS + selected_features].copy()
    validation_messages = validate_outputs(clustering, selected_features)

    selected_summary = candidate_summary[
        candidate_summary["selection_status"].eq("selected")
    ].copy()
    excluded_summary = candidate_summary[
        candidate_summary["selection_status"].eq("excluded")
    ].copy()
    feature_dictionary = selected_summary[
        [
            "feature_name",
            "category",
            "definition",
            "formula",
            "source_variables",
            "unit",
            "missing_pct",
            "business_rationale",
            "selection_reason",
        ]
    ].copy()

    engineering_report = generate_feature_engineering_report(
        input_path=input_path,
        candidate_summary=candidate_summary,
        selected_summary=selected_summary,
        validation_messages=validation_messages,
    )
    selection_report = generate_feature_selection_report(
        candidate_summary=candidate_summary,
        selected_summary=selected_summary,
        excluded_summary=excluded_summary,
        selected_corr_pairs=selected_corr_pairs,
    )

    save_artifacts(
        clustering=clustering,
        candidate_summary=candidate_summary,
        selected_summary=selected_summary,
        excluded_summary=excluded_summary,
        feature_dictionary=feature_dictionary,
        feature_engineering_report=engineering_report,
        feature_selection_report=selection_report,
    )

    print("Clustering dataset generation complete.")
    print(f"Input: {input_path}")
    print(f"Rows: {len(clustering):,}")
    print(f"Columns: {len(clustering.columns):,}")
    print(f"Selected features: {len(selected_features):,}")
    print(f"Candidate features evaluated: {len(candidate_summary):,}")
    print(f"Excluded features: {len(excluded_summary):,}")
    print(f"CSV: {CLUSTERING_CSV}")
    print(f"Parquet: {CLUSTERING_PARQUET}")
    print(f"Reports: {OUTPUTS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
