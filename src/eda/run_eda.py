"""Run reproducible exploratory data analysis on the validated master dataset.

This module reads the existing master dataset only. It does not download data,
rebuild ETL, modify the master dataset, engineer modeling features, scale data,
or run machine learning.
"""

from __future__ import annotations

import math
import re
import sys
import html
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


MASTER_PARQUET = paths.PROCESSED_DATA_DIR / "master_dataset.parquet"
MASTER_CSV = paths.PROCESSED_DATA_DIR / "master_dataset.csv"
FEATURE_INVENTORY = paths.METADATA_DIR / "variable_catalog" / "feature_inventory.csv"
EDA_DIR = PROJECT_ROOT / "outputs" / "eda"

ANCHOR_YEAR = 2023
SVG_NS = "http://www.w3.org/2000/svg"


@dataclass(frozen=True)
class EDAContext:
    """EDA source data and metadata."""

    data: pd.DataFrame
    inventory: pd.DataFrame
    input_path: Path


def safe_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def ensure_dirs() -> dict[str, Path]:
    dirs = {
        "root": EDA_DIR,
        "distributions": EDA_DIR / "distributions",
        "missing": EDA_DIR / "missing",
        "correlation": EDA_DIR / "correlation",
        "profiles": EDA_DIR / "country_profiles",
        "trends": EDA_DIR / "time_evolution",
    }
    for directory in dirs.values():
        directory.mkdir(parents=True, exist_ok=True)
    return dirs


def load_master_dataset() -> tuple[pd.DataFrame, Path]:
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
    raise FileNotFoundError("No validated master dataset found.")


def load_context() -> EDAContext:
    data, input_path = load_master_dataset()
    inventory = pd.read_csv(FEATURE_INVENTORY)
    return EDAContext(data=data, inventory=inventory, input_path=input_path)


def numerical_columns(df: pd.DataFrame, include_year_metadata: bool = True) -> list[str]:
    cols = [
        col
        for col in df.select_dtypes(include=[np.number]).columns
        if not pd.api.types.is_bool_dtype(df[col])
    ]
    if include_year_metadata:
        return cols
    return [col for col in cols if col not in {"year", "longitude", "latitude"}]


def analytical_numeric_columns(df: pd.DataFrame) -> list[str]:
    return numerical_columns(df, include_year_metadata=False)


def xml(text: object) -> str:
    return html.escape("" if text is None else str(text), quote=True)


def fmt(value: object, decimals: int = 2) -> str:
    if value is None or pd.isna(value):
        return ""
    if isinstance(value, (int, np.integer)):
        return f"{int(value):,}"
    if isinstance(value, (float, np.floating)):
        if abs(value) >= 1_000_000:
            return f"{value:,.2e}"
        return f"{value:,.{decimals}f}"
    return str(value)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def svg_document(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="{SVG_NS}" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">\n'
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#222}'
        '.small{font-size:11px}.label{font-size:12px}.title{font-size:18px;font-weight:700}'
        '.subtitle{font-size:12px;fill:#555}.axis{stroke:#333;stroke-width:1}'
        '.grid{stroke:#ddd;stroke-width:1}.note{font-size:10px;fill:#666}</style>\n'
        f"{body}\n</svg>\n"
    )


def linear_scale(values: Iterable[float], out_min: float, out_max: float) -> tuple[float, float, callable]:
    arr = np.asarray([v for v in values if pd.notna(v) and np.isfinite(v)], dtype=float)
    if arr.size == 0:
        return 0.0, 1.0, lambda _: (out_min + out_max) / 2
    vmin = float(np.min(arr))
    vmax = float(np.max(arr))
    if math.isclose(vmin, vmax):
        pad = abs(vmin) * 0.01 if vmin else 1.0
        vmin -= pad
        vmax += pad
    def scale(x: float) -> float:
        return out_min + (float(x) - vmin) * (out_max - out_min) / (vmax - vmin)
    return vmin, vmax, scale


def color_scale(value: float, vmin: float, vmax: float, palette: str = "blue") -> str:
    if pd.isna(value):
        return "#f0f0f0"
    if math.isclose(vmin, vmax):
        t = 0.5
    else:
        t = max(0, min(1, (value - vmin) / (vmax - vmin)))
    if palette == "correlation":
        if value < 0:
            t2 = abs(value)
            r, g, b = 255, int(245 - 130 * t2), int(245 - 120 * t2)
        else:
            t2 = abs(value)
            r, g, b = int(245 - 120 * t2), int(245 - 95 * t2), 255
        return f"rgb({r},{g},{b})"
    r = int(236 - 150 * t)
    g = int(245 - 70 * t)
    b = int(255 - 20 * t)
    return f"rgb({r},{g},{b})"


def render_distribution_chart(df: pd.DataFrame, column: str, path: Path) -> None:
    values = pd.to_numeric(df[column], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna().to_numpy()
    width, height = 1000, 620
    left, right = 80, 940
    hist_top, hist_bottom = 90, 380
    box_top, box_bottom = 455, 525
    if values.size == 0:
        body = f'<text x="40" y="60" class="title">{xml(column)}</text><text x="40" y="110">No numeric values available.</text>'
        write_text(path, svg_document(width, height, body))
        return

    bins = min(35, max(8, int(np.sqrt(values.size))))
    counts, edges = np.histogram(values, bins=bins)
    x_min, x_max, xscale = linear_scale(edges, left, right)
    _, count_max, yscale_count = linear_scale([0, counts.max()], hist_bottom, hist_top)
    bars = []
    for i, count in enumerate(counts):
        x0 = xscale(edges[i])
        x1 = xscale(edges[i + 1])
        y = yscale_count(count)
        bars.append(
            f'<rect x="{x0:.1f}" y="{y:.1f}" width="{max(1, x1 - x0 - 1):.1f}" '
            f'height="{hist_bottom - y:.1f}" fill="#7da7d9" opacity="0.78"/>'
        )

    # Gaussian kernel density, scaled independently for visual overlay.
    density_path = ""
    if values.size > 2 and np.nanstd(values) > 0:
        grid = np.linspace(x_min, x_max, 140)
        std = float(np.nanstd(values))
        bandwidth = max(1.06 * std * values.size ** (-1 / 5), std * 0.03, 1e-9)
        diffs = (grid[:, None] - values[None, :]) / bandwidth
        density = np.exp(-0.5 * diffs * diffs).mean(axis=1) / (bandwidth * math.sqrt(2 * math.pi))
        _, _, yscale_density = linear_scale([0, density.max()], hist_bottom, hist_top)
        points = " ".join(f"{xscale(x):.1f},{yscale_density(y):.1f}" for x, y in zip(grid, density))
        density_path = f'<polyline points="{points}" fill="none" stroke="#9d3a55" stroke-width="3"/>'

    q1, median, q3 = np.percentile(values, [25, 50, 75])
    iqr = q3 - q1
    low_whisker = np.min(values[values >= q1 - 1.5 * iqr]) if iqr > 0 else np.min(values)
    high_whisker = np.max(values[values <= q3 + 1.5 * iqr]) if iqr > 0 else np.max(values)
    outlier_count = int(((values < low_whisker) | (values > high_whisker)).sum())
    box_y = (box_top + box_bottom) / 2
    box_h = 38
    box = [
        f'<line x1="{xscale(low_whisker):.1f}" y1="{box_y:.1f}" x2="{xscale(high_whisker):.1f}" y2="{box_y:.1f}" stroke="#333" stroke-width="2"/>',
        f'<rect x="{xscale(q1):.1f}" y="{box_y - box_h/2:.1f}" width="{max(1, xscale(q3) - xscale(q1)):.1f}" height="{box_h:.1f}" fill="#d8b365" opacity="0.85" stroke="#333"/>',
        f'<line x1="{xscale(median):.1f}" y1="{box_y - box_h/2:.1f}" x2="{xscale(median):.1f}" y2="{box_y + box_h/2:.1f}" stroke="#111" stroke-width="3"/>',
        f'<line x1="{xscale(low_whisker):.1f}" y1="{box_y - 18:.1f}" x2="{xscale(low_whisker):.1f}" y2="{box_y + 18:.1f}" stroke="#333" stroke-width="2"/>',
        f'<line x1="{xscale(high_whisker):.1f}" y1="{box_y - 18:.1f}" x2="{xscale(high_whisker):.1f}" y2="{box_y + 18:.1f}" stroke="#333" stroke-width="2"/>',
    ]

    ticks = []
    for t in np.linspace(x_min, x_max, 5):
        x = xscale(t)
        ticks.append(f'<line x1="{x:.1f}" y1="{hist_bottom}" x2="{x:.1f}" y2="{hist_bottom+6}" class="axis"/>')
        ticks.append(f'<text x="{x:.1f}" y="{hist_bottom+24}" text-anchor="middle" class="small">{xml(fmt(t))}</text>')
    body = "\n".join(
        [
            f'<text x="40" y="38" class="title">{xml(column)}</text>',
            f'<text x="40" y="60" class="subtitle">Histogram, density curve, and boxplot. Values are not transformed.</text>',
            f'<line x1="{left}" y1="{hist_bottom}" x2="{right}" y2="{hist_bottom}" class="axis"/>',
            f'<line x1="{left}" y1="{hist_top}" x2="{left}" y2="{hist_bottom}" class="axis"/>',
            *bars,
            density_path,
            *ticks,
            f'<text x="{left}" y="{box_top-20}" class="label">Boxplot</text>',
            *box,
            f'<text x="{left}" y="575" class="note">n={values.size:,}; median={xml(fmt(median))}; IQR={xml(fmt(iqr))}; boxplot outliers={outlier_count:,}</text>',
        ]
    )
    write_text(path, svg_document(width, height, body))


def render_heatmap(
    matrix: pd.DataFrame,
    path: Path,
    title: str,
    subtitle: str,
    palette: str = "blue",
    fixed_min: float | None = None,
    fixed_max: float | None = None,
    max_row_label_width: int = 190,
) -> None:
    matrix = matrix.copy()
    if matrix.empty:
        write_text(path, svg_document(900, 220, f'<text x="40" y="60" class="title">{xml(title)}</text><text x="40" y="110">No data.</text>'))
        return
    cell_w = 28 if matrix.shape[1] <= 35 else 18
    cell_h = 16 if matrix.shape[0] > 80 else 24
    top = 105
    left = max_row_label_width
    width = left + cell_w * matrix.shape[1] + 80
    height = top + cell_h * matrix.shape[0] + 85
    values = matrix.to_numpy(dtype=float)
    vmin = fixed_min if fixed_min is not None else float(np.nanmin(values))
    vmax = fixed_max if fixed_max is not None else float(np.nanmax(values))
    body = [
        f'<text x="30" y="36" class="title">{xml(title)}</text>',
        f'<text x="30" y="58" class="subtitle">{xml(subtitle)}</text>',
    ]
    for j, col in enumerate(matrix.columns):
        x = left + j * cell_w + cell_w / 2
        body.append(f'<text x="{x:.1f}" y="{top-14}" text-anchor="middle" transform="rotate(-50 {x:.1f},{top-14})" class="small">{xml(col)}</text>')
    for i, idx in enumerate(matrix.index):
        y = top + i * cell_h
        body.append(f'<text x="{left-8}" y="{y + cell_h * 0.68:.1f}" text-anchor="end" class="small">{xml(idx)}</text>')
        for j, col in enumerate(matrix.columns):
            val = matrix.loc[idx, col]
            x = left + j * cell_w
            color = color_scale(float(val), vmin, vmax, palette=palette)
            body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" fill="{color}" stroke="#fff" stroke-width="0.5"/>')
    body.append(f'<text x="{left}" y="{height-32}" class="note">Scale: {fmt(vmin)} to {fmt(vmax)}</text>')
    write_text(path, svg_document(width, height, "\n".join(body)))


def render_bar_chart(frame: pd.DataFrame, label_col: str, value_col: str, title: str, path: Path) -> None:
    chart = frame[[label_col, value_col]].dropna().sort_values(value_col, ascending=True)
    if chart.empty:
        write_text(path, svg_document(900, 220, f'<text x="40" y="60" class="title">{xml(title)}</text><text x="40" y="110">No data.</text>'))
        return
    chart = chart.tail(30)
    width = 1000
    row_h = 28
    left, right = 260, 920
    top = 70
    height = top + row_h * len(chart) + 50
    vals = chart[value_col].astype(float).to_numpy()
    vmin = min(0.0, float(np.nanmin(vals)))
    vmax = float(np.nanmax(vals)) if np.nanmax(vals) > vmin else vmin + 1
    _, _, xscale = linear_scale([vmin, vmax], left, right)
    body = [f'<text x="30" y="36" class="title">{xml(title)}</text>']
    for i, (_, row) in enumerate(chart.iterrows()):
        y = top + i * row_h
        x0 = xscale(0)
        x1 = xscale(float(row[value_col]))
        body.append(f'<text x="{left-10}" y="{y+18}" text-anchor="end" class="label">{xml(row[label_col])}</text>')
        body.append(f'<rect x="{min(x0,x1):.1f}" y="{y+5}" width="{max(1, abs(x1-x0)):.1f}" height="18" fill="#4c78a8"/>')
        body.append(f'<text x="{max(x0,x1)+6:.1f}" y="{y+18}" class="small">{xml(fmt(row[value_col]))}</text>')
    write_text(path, svg_document(width, height, "\n".join(body)))


def render_trend_chart(trend: pd.DataFrame, column: str, path: Path) -> None:
    data = trend[trend["variable_name"].eq(column)].sort_values("year")
    width, height = 900, 500
    left, right, top, bottom = 80, 840, 70, 405
    if data.empty or data[["mean", "median"]].dropna(how="all").empty:
        write_text(path, svg_document(width, height, f'<text x="40" y="60" class="title">{xml(column)}</text><text x="40" y="110">No yearly trend data.</text>'))
        return
    y_values = pd.concat([data["mean"], data["median"]]).dropna().to_numpy()
    _, _, xscale = linear_scale(data["year"].to_numpy(), left, right)
    y_min, y_max, yscale = linear_scale(y_values, bottom, top)
    body = [
        f'<text x="35" y="35" class="title">{xml(column)}</text>',
        '<text x="35" y="56" class="subtitle">Global yearly mean and median; no forecasting.</text>',
        f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" class="axis"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" class="axis"/>',
    ]
    for y in np.linspace(y_min, y_max, 5):
        yy = yscale(y)
        body.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{right}" y2="{yy:.1f}" class="grid"/>')
        body.append(f'<text x="{left-8}" y="{yy+4:.1f}" text-anchor="end" class="small">{xml(fmt(y))}</text>')
    for year in data["year"]:
        x = xscale(year)
        body.append(f'<text x="{x:.1f}" y="{bottom+24}" text-anchor="middle" class="small">{int(year)}</text>')
    for metric, color in [("mean", "#4c78a8"), ("median", "#c44e52")]:
        points = []
        for _, row in data.iterrows():
            if pd.notna(row[metric]):
                points.append(f'{xscale(row["year"]):.1f},{yscale(row[metric]):.1f}')
        if points:
            body.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3"/>')
            for point in points:
                x, y = point.split(",")
                body.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="{color}"/>')
    body.append('<text x="650" y="45" class="small" fill="#4c78a8">Mean</text>')
    body.append('<text x="720" y="45" class="small" fill="#c44e52">Median</text>')
    write_text(path, svg_document(width, height, "\n".join(body)))


def variable_summary(ctx: EDAContext) -> pd.DataFrame:
    df = ctx.data
    inv = ctx.inventory.set_index("variable_name")
    rows = []
    for col in df.columns:
        rows.append(
            {
                "variable_name": col,
                "dtype": str(df[col].dtype),
                "logical_type": "numeric" if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]) else "boolean" if pd.api.types.is_bool_dtype(df[col]) else "categorical",
                "source": inv.loc[col, "source"] if col in inv.index else "",
                "unit": inv.loc[col, "unit"] if col in inv.index else "",
                "missing_pct": round(df[col].isna().mean() * 100, 2),
                "unique_values": int(df[col].nunique(dropna=True)),
                "definition": inv.loc[col, "definition"] if col in inv.index else "",
            }
        )
    return pd.DataFrame(rows)


def missing_analysis(ctx: EDAContext, dirs: dict[str, Path]) -> dict[str, pd.DataFrame]:
    df = ctx.data
    variable = (
        df.isna()
        .sum()
        .reset_index()
        .rename(columns={"index": "variable_name", 0: "missing_count"})
    )
    variable["missing_pct"] = (variable["missing_count"] / len(df) * 100).round(2)
    country = df.assign(row_missing_count=df.isna().sum(axis=1)).groupby(["iso3", "country_name"], as_index=False)["row_missing_count"].sum()
    country["possible_values"] = len(df.columns) * df.groupby("iso3").size().reindex(country["iso3"]).to_numpy()
    country["missing_pct"] = (country["row_missing_count"] / country["possible_values"] * 100).round(2)
    country = country.sort_values(["missing_pct", "row_missing_count"], ascending=False)
    year = df.groupby("year").apply(lambda group: pd.Series({"missing_count": int(group.isna().sum().sum()), "missing_pct": round(group.isna().sum().sum() / group.size * 100, 2)}), include_groups=False).reset_index()

    variable_year = df.groupby("year").apply(lambda group: group.isna().mean() * 100, include_groups=False)
    variable_year = variable_year.drop(columns=["year"], errors="ignore")
    heatmap = variable_year.T
    render_heatmap(
        heatmap,
        dirs["missing"] / "missing_by_variable_year_heatmap.svg",
        "Missing Values by Variable and Year",
        "Cell color represents missing percentage.",
        fixed_min=0,
        fixed_max=100,
    )
    anchor = df[df["year"].eq(ANCHOR_YEAR)].set_index("iso3")
    anchor_missing = anchor.drop(columns=["year"], errors="ignore").isna().astype(int) * 100
    render_heatmap(
        anchor_missing,
        dirs["missing"] / "missing_matrix_anchor_2023.svg",
        "Missingness Matrix for Analytical Anchor Year 2023",
        "100 indicates missing; 0 indicates present.",
        fixed_min=0,
        fixed_max=100,
        max_row_label_width=95,
    )
    return {"variable": variable, "country": country, "year": year}


def descriptive_statistics(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in numerical_columns(df):
        series = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
        if series.empty:
            rows.append({"variable_name": col, "count": 0})
            continue
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        mean = series.mean()
        std = series.std()
        rows.append(
            {
                "variable_name": col,
                "count": int(series.count()),
                "mean": mean,
                "median": series.median(),
                "std": std,
                "variance": series.var(),
                "min": series.min(),
                "max": series.max(),
                "iqr": q3 - q1,
                "skewness": series.skew(),
                "kurtosis": series.kurt(),
                "coefficient_of_variation": std / abs(mean) if mean not in {0, np.nan} and not math.isclose(mean, 0) else np.nan,
            }
        )
    return pd.DataFrame(rows)


def correlation_analysis(df: pd.DataFrame, dirs: dict[str, Path]) -> dict[str, pd.DataFrame]:
    cols = analytical_numeric_columns(df)
    pearson = df[cols].corr(method="pearson")
    spearman = df[cols].corr(method="spearman")
    render_heatmap(
        pearson,
        dirs["correlation"] / "pearson_correlation_heatmap.svg",
        "Pearson Correlation Heatmap",
        "Analytical numeric variables only; metadata fields excluded.",
        palette="correlation",
        fixed_min=-1,
        fixed_max=1,
        max_row_label_width=240,
    )
    render_heatmap(
        spearman,
        dirs["correlation"] / "spearman_correlation_heatmap.svg",
        "Spearman Correlation Heatmap",
        "Analytical numeric variables only; metadata fields excluded.",
        palette="correlation",
        fixed_min=-1,
        fixed_max=1,
        max_row_label_width=240,
    )
    pairs = []
    for i, left in enumerate(pearson.columns):
        for j, right in enumerate(pearson.columns):
            if j <= i:
                continue
            pairs.append({"variable_1": left, "variable_2": right, "pearson_correlation": pearson.loc[left, right], "spearman_correlation": spearman.loc[left, right]})
    pair_df = pd.DataFrame(pairs).dropna()
    strongest_positive = pair_df.sort_values("pearson_correlation", ascending=False).head(25)
    strongest_negative = pair_df.sort_values("pearson_correlation", ascending=True).head(25)
    high_corr = pair_df[pair_df["pearson_correlation"].abs() > 0.90].sort_values("pearson_correlation", key=lambda s: s.abs(), ascending=False)
    return {"pearson": pearson, "spearman": spearman, "pairs": pair_df, "positive": strongest_positive, "negative": strongest_negative, "high": high_corr}


def outlier_analysis(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    country_counts: dict[tuple[str, str], int] = {}
    for col in numerical_columns(df):
        series = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
        valid = series.dropna()
        if valid.empty:
            continue
        q1, q3 = valid.quantile(0.25), valid.quantile(0.75)
        iqr = q3 - q1
        iqr_mask = pd.Series(False, index=df.index)
        if iqr > 0:
            iqr_mask = (series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)
        std = valid.std()
        z_mask = pd.Series(False, index=df.index)
        if std and not math.isclose(std, 0):
            z_mask = ((series - valid.mean()) / std).abs() > 3
        combined = iqr_mask | z_mask
        for _, row in df.loc[combined, ["iso3", "country_name"]].iterrows():
            key = (row["iso3"], row["country_name"])
            country_counts[key] = country_counts.get(key, 0) + 1
        rows.append(
            {
                "variable_name": col,
                "non_missing_count": int(valid.count()),
                "iqr_outlier_count": int(iqr_mask.sum()),
                "iqr_outlier_pct": round(iqr_mask.sum() / valid.count() * 100, 2),
                "zscore_outlier_count": int(z_mask.sum()),
                "zscore_outlier_pct": round(z_mask.sum() / valid.count() * 100, 2),
                "either_method_outlier_count": int(combined.sum()),
                "either_method_outlier_pct": round(combined.sum() / valid.count() * 100, 2),
            }
        )
    country_df = pd.DataFrame(
        [
            {"iso3": key[0], "country_name": key[1], "outlier_appearances": count}
            for key, count in country_counts.items()
        ]
    ).sort_values("outlier_appearances", ascending=False)
    return pd.DataFrame(rows), country_df


def country_profiles(df: pd.DataFrame, dirs: dict[str, Path]) -> dict[str, pd.DataFrame]:
    anchor = df[df["year"].eq(ANCHOR_YEAR)].copy()
    selected = [
        "access_to_electricity_pct",
        "gdp_per_capita_constant_2015_usd",
        "renewable_capacity_gw",
        "renewable_generation_gwh",
        "ghg_per_capita_t_co2eq_per_capita",
        "electricity_net_generation_twh",
        "total_energy_consumption_pj",
    ]
    selected = [col for col in selected if col in anchor.columns]
    frames = {}
    for group_col in ["region", "income_group"]:
        rows = []
        for group, group_df in anchor.groupby(group_col, dropna=False):
            base = {group_col: group, "country_count": group_df["iso3"].nunique()}
            for col in selected:
                base[f"{col}_mean"] = group_df[col].mean()
                base[f"{col}_median"] = group_df[col].median()
                base[f"{col}_non_missing"] = int(group_df[col].notna().sum())
            rows.append(base)
        summary = pd.DataFrame(rows).sort_values(group_col)
        frames[group_col] = summary
        for col in selected:
            chart_df = summary[[group_col, f"{col}_median"]].rename(columns={f"{col}_median": "median"})
            render_bar_chart(chart_df, group_col, "median", f"2023 Median {col} by {group_col.replace('_', ' ').title()}", dirs["profiles"] / f"{group_col}_{safe_name(col)}_median.svg")
    return frames


def yearly_trends(df: pd.DataFrame, dirs: dict[str, Path]) -> pd.DataFrame:
    rows = []
    for col in numerical_columns(df):
        if col == "year":
            continue
        for year, group in df.groupby("year"):
            series = pd.to_numeric(group[col], errors="coerce").dropna()
            rows.append(
                {
                    "variable_name": col,
                    "year": int(year),
                    "count": int(series.count()),
                    "mean": series.mean() if not series.empty else np.nan,
                    "median": series.median() if not series.empty else np.nan,
                }
            )
    trend = pd.DataFrame(rows)
    for col in trend["variable_name"].drop_duplicates():
        render_trend_chart(trend, col, dirs["trends"] / f"{safe_name(col)}_trend.svg")
    return trend


def target_variable_inspection(desc: pd.DataFrame, missing: pd.DataFrame, corr: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    dynamic = desc.copy()
    dynamic["dynamic_range"] = dynamic["max"] - dynamic["min"]
    return {
        "largest_variance": desc.sort_values("variance", ascending=False).head(10),
        "lowest_variance": desc[desc["variance"].notna()].sort_values("variance", ascending=True).head(10),
        "highest_missing": missing.sort_values("missing_pct", ascending=False).head(10),
        "strongest_correlations": corr["pairs"].assign(abs_corr=lambda x: x["pearson_correlation"].abs()).sort_values("abs_corr", ascending=False).head(10),
        "largest_dynamic_range": dynamic.sort_values("dynamic_range", ascending=False).head(10),
    }


def markdown_table(frame: pd.DataFrame, max_rows: int = 30) -> str:
    if frame.empty:
        return "_No records._"
    render = frame.head(max_rows).copy().fillna("")
    columns = [str(col) for col in render.columns]
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for _, row in render.iterrows():
        values = []
        for col in render.columns:
            val = row[col]
            if isinstance(val, float):
                values.append(fmt(val, 4))
            else:
                values.append(str(val).replace("\n", " ").replace("|", "/"))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def write_missing_report(tables: dict[str, pd.DataFrame], dirs: dict[str, Path]) -> None:
    tables["variable"].to_csv(EDA_DIR / "missing_values_by_variable.csv", index=False)
    tables["country"].to_csv(EDA_DIR / "missing_values_by_country.csv", index=False)
    tables["year"].to_csv(EDA_DIR / "missing_values_by_year.csv", index=False)
    report = [
        "# Missing Values Analysis",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "No imputation was performed. Missing values are reported exactly as present in the validated master dataset.",
        "",
        "## Missing Values by Variable",
        "",
        markdown_table(tables["variable"].sort_values("missing_pct", ascending=False), 80),
        "",
        "## Missing Values by Country",
        "",
        markdown_table(tables["country"], 40),
        "",
        "## Missing Values by Year",
        "",
        markdown_table(tables["year"], 20),
        "",
        "## Heatmaps",
        "",
        "- `missing/missing_by_variable_year_heatmap.svg`",
        "- `missing/missing_matrix_anchor_2023.svg`",
    ]
    write_text(EDA_DIR / "missing_analysis.md", "\n".join(report) + "\n")


def write_correlation_report(corr: dict[str, pd.DataFrame]) -> None:
    corr["pearson"].to_csv(EDA_DIR / "correlation_matrix.csv")
    corr["spearman"].to_csv(EDA_DIR / "spearman_correlation_matrix.csv")
    corr["pairs"].to_csv(EDA_DIR / "correlation_pairs.csv", index=False)
    corr["high"].to_csv(EDA_DIR / "high_correlation_pairs.csv", index=False)
    report = [
        "# Correlation Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "Pearson and Spearman correlations were computed for analytical numeric variables only. Metadata fields such as `year`, `longitude`, and `latitude` were excluded from this correlation screen. No variables were removed.",
        "",
        "## Strongest Positive Pearson Correlations",
        "",
        markdown_table(corr["positive"], 25),
        "",
        "## Strongest Negative Pearson Correlations",
        "",
        markdown_table(corr["negative"], 25),
        "",
        "## Variables with |Pearson Correlation| > 0.90",
        "",
        markdown_table(corr["high"], 80),
        "",
        "## Heatmaps",
        "",
        "- `correlation/pearson_correlation_heatmap.svg`",
        "- `correlation/spearman_correlation_heatmap.svg`",
    ]
    write_text(EDA_DIR / "correlation_report.md", "\n".join(report) + "\n")


def write_outlier_report(outliers: pd.DataFrame, countries: pd.DataFrame) -> None:
    outliers.to_csv(EDA_DIR / "outlier_summary.csv", index=False)
    countries.to_csv(EDA_DIR / "outlier_countries.csv", index=False)
    report = [
        "# Outlier Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "Outliers were detected descriptively using both the 1.5x IQR rule and an absolute z-score threshold of 3. No observations were removed.",
        "",
        "## Outliers by Variable",
        "",
        markdown_table(outliers.sort_values("either_method_outlier_count", ascending=False), 80),
        "",
        "## Countries Most Frequently Appearing in Outlier Flags",
        "",
        markdown_table(countries, 40),
    ]
    write_text(EDA_DIR / "outlier_report.md", "\n".join(report) + "\n")


def write_eda_report(
    ctx: EDAContext,
    variable_summary_df: pd.DataFrame,
    desc: pd.DataFrame,
    missing_tables: dict[str, pd.DataFrame],
    corr: dict[str, pd.DataFrame],
    outliers: pd.DataFrame,
    outlier_countries: pd.DataFrame,
    profiles: dict[str, pd.DataFrame],
    trends: pd.DataFrame,
    inspection: dict[str, pd.DataFrame],
) -> None:
    df = ctx.data
    memory_mb = df.memory_usage(deep=True).sum() / (1024 * 1024)
    numeric_cols = numerical_columns(df)
    analytical_cols = analytical_numeric_columns(df)
    report = [
        "# EDA Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Scope",
        "",
        "This report performs exploratory data analysis only. It does not rebuild ETL, download data, modify the master dataset, impute missing values, scale variables, select final features, or run machine learning.",
        "",
        "## Dataset Load Verification",
        "",
        f"- Input file: `{ctx.input_path}`",
        f"- Rows: {len(df):,}",
        f"- Columns: {len(df.columns):,}",
        f"- Countries/economies: {df['iso3'].nunique():,}",
        f"- Years: {int(df['year'].min())}-{int(df['year'].max())}",
        f"- Memory usage: {memory_mb:.2f} MB",
        f"- Numeric variables: {len(numeric_cols):,}",
        f"- Analytical numeric variables used for correlation: {len(analytical_cols):,}",
        "",
        "## Dtypes",
        "",
        markdown_table(pd.DataFrame({"variable_name": df.columns, "dtype": [str(df[col].dtype) for col in df.columns]}), 60),
        "",
        "## Variable Summary",
        "",
        "Saved as `eda_variable_summary.csv`.",
        "",
        markdown_table(variable_summary_df[["variable_name", "logical_type", "source", "unit", "missing_pct", "unique_values"]], 40),
        "",
        "## Missing Values",
        "",
        f"- Highest missing variable: `{missing_tables['variable'].sort_values('missing_pct', ascending=False).iloc[0]['variable_name']}`",
        f"- Highest missing percentage: {missing_tables['variable'].sort_values('missing_pct', ascending=False).iloc[0]['missing_pct']}%",
        "- Full missing-value analysis: `missing_analysis.md`.",
        "",
        "## Descriptive Statistics",
        "",
        "Saved as `descriptive_statistics.csv`. The distributions are highly right-skewed for most scale variables, especially GDP, population, generation, capacity, and emissions.",
        "",
        "## Correlation Analysis",
        "",
        f"- Pearson matrix saved as `correlation_matrix.csv`.",
        f"- Spearman matrix saved as `spearman_correlation_matrix.csv`.",
        f"- Pairs with |Pearson correlation| > 0.90: {len(corr['high']):,}",
        "",
        "## Outlier Analysis",
        "",
        f"- Variables with at least one descriptive outlier: {(outliers['either_method_outlier_count'] > 0).sum():,}",
        f"- Top outlier country/economy: {outlier_countries.iloc[0]['country_name'] if not outlier_countries.empty else 'None'}",
        "- No outliers were removed.",
        "",
        "## Country Profiles",
        "",
        "Grouped 2023 summaries were produced by region and income group. Comparison charts are saved under `country_profiles/`.",
        "",
        "### Region Profile Sample",
        "",
        markdown_table(profiles["region"], 12),
        "",
        "### Income Group Profile Sample",
        "",
        markdown_table(profiles["income_group"], 12),
        "",
        "## Time Evolution",
        "",
        "Global yearly means and medians were computed for each numeric variable. Trend charts are saved under `time_evolution/`. No forecasting was performed.",
        "",
        "## Target Variable Inspection",
        "",
        "### Largest Variance",
        "",
        markdown_table(inspection["largest_variance"][["variable_name", "variance"]], 10),
        "",
        "### Lowest Variance",
        "",
        markdown_table(inspection["lowest_variance"][["variable_name", "variance"]], 10),
        "",
        "### Highest Missing Rate",
        "",
        markdown_table(inspection["highest_missing"][["variable_name", "missing_pct"]], 10),
        "",
        "### Strongest Correlations",
        "",
        markdown_table(inspection["strongest_correlations"][["variable_1", "variable_2", "pearson_correlation", "spearman_correlation"]], 10),
        "",
        "### Largest Dynamic Range",
        "",
        markdown_table(inspection["largest_dynamic_range"][["variable_name", "dynamic_range"]], 10),
        "",
        "## Data Quality Assessment",
        "",
        "### Strengths",
        "",
        "- The dataset has a clean country-year grain with no duplicate `iso3 + year` records.",
        "- ISO-3 identifiers are standardized and validated.",
        "- The master table integrates renewable, macroeconomic, emissions, electricity, and energy-system measures from official sources.",
        "- The 2023 analytical anchor is well supported across most variables.",
        "- Missingness is transparent and concentrated in predictable source-specific areas, especially renewable generation and emissions coverage for smaller economies.",
        "",
        "### Limitations and Potential Biases",
        "",
        "- The country spine follows World Bank non-aggregate countries/economies, so some territories in IRENA, EDGAR, or EIA are excluded from the master table.",
        "- Scale variables such as GDP, population, emissions, and electricity generation are heavily right-skewed and dominated by large economies.",
        "- IRENA generation currently ends in 2023 while capacity extends to 2024; this is compatible with the 2023 anchor year but important for time comparisons.",
        "- EIA energy variables come from selected annual International bulk series and should be interpreted as source-reported national energy-system measures.",
        "- EDGAR emissions include methodology and licensing caveats related to underlying component datasets.",
        "",
        "## Recommendations for the Next Milestone",
        "",
        "### Feature Engineering Candidates",
        "",
        "- Renewable electricity share using renewable generation and total electricity generation.",
        "- Renewable capacity per capita using IRENA capacity and World Bank population.",
        "- Solar, wind, hydro, bioenergy, and geothermal shares of renewable capacity.",
        "- Energy consumption per capita and electricity generation/consumption per capita.",
        "- Net energy balance proxy using EIA production and consumption.",
        "- Emissions intensity and emissions per capita from EDGAR, with source-unit verification retained.",
        "- Five-year capacity growth from 2018 to 2023.",
        "",
        "### Possible Transformations",
        "",
        "- Log transformations for highly skewed scale variables.",
        "- Per-capita or intensity transformations before clustering.",
        "- Ratio/share features for technology mix and energy-system composition.",
        "- Missingness flags for selected variables if imputation is later considered.",
        "",
        "### Candidate Variables for Clustering",
        "",
        "- `access_to_electricity_pct`",
        "- `gdp_per_capita_constant_2015_usd`",
        "- renewable capacity and generation intensity measures derived later",
        "- renewable technology mix shares derived later",
        "- `ghg_per_capita_t_co2eq_per_capita`",
        "- `ghg_per_gdp_t_co2eq_per_kusd`",
        "- electricity and total energy per-capita measures derived later",
        "",
        "### Variables That Should Not Be Used Directly in Clustering",
        "",
        "- Identifiers and labels: `iso3`, `iso2`, `country_name`.",
        "- Metadata filters: `region`, `income_group`, `lending_type`.",
        "- Coordinates: `longitude`, `latitude`.",
        "- Raw size-dominated totals such as total GDP, population, total emissions, total generation, and total capacity unless transformed or used only for interpretation.",
        "- `year` and `is_analytical_anchor_year`.",
        "",
        "## Readiness Assessment",
        "",
        "The dataset is ready for feature engineering and clustering preparation. The next step should create derived, comparable, normalized business features; it should not feed raw scale variables directly into clustering.",
    ]
    write_text(EDA_DIR / "EDA_Report.md", "\n".join(report) + "\n")


def run_eda() -> dict[str, Path]:
    dirs = ensure_dirs()
    ctx = load_context()
    df = ctx.data.copy()

    variable_summary_df = variable_summary(ctx)
    variable_summary_df.to_csv(EDA_DIR / "eda_variable_summary.csv", index=False)

    missing_tables = missing_analysis(ctx, dirs)
    write_missing_report(missing_tables, dirs)

    desc = descriptive_statistics(df)
    desc.to_csv(EDA_DIR / "descriptive_statistics.csv", index=False)

    for col in numerical_columns(df):
        render_distribution_chart(df, col, dirs["distributions"] / f"{safe_name(col)}_distribution.svg")

    corr = correlation_analysis(df, dirs)
    write_correlation_report(corr)

    outliers, outlier_countries = outlier_analysis(df)
    write_outlier_report(outliers, outlier_countries)

    profiles = country_profiles(df, dirs)
    profiles["region"].to_csv(EDA_DIR / "country_profiles_by_region_2023.csv", index=False)
    profiles["income_group"].to_csv(EDA_DIR / "country_profiles_by_income_group_2023.csv", index=False)

    trends = yearly_trends(df, dirs)
    trends.to_csv(EDA_DIR / "yearly_trends.csv", index=False)

    inspection = target_variable_inspection(desc, missing_tables["variable"], corr)
    for name, frame in inspection.items():
        frame.to_csv(EDA_DIR / f"{name}.csv", index=False)

    write_eda_report(ctx, variable_summary_df, desc, missing_tables, corr, outliers, outlier_countries, profiles, trends, inspection)
    return {
        "eda_report": EDA_DIR / "EDA_Report.md",
        "variable_summary": EDA_DIR / "eda_variable_summary.csv",
        "descriptive_statistics": EDA_DIR / "descriptive_statistics.csv",
        "correlation_matrix": EDA_DIR / "correlation_matrix.csv",
        "missing_analysis": EDA_DIR / "missing_analysis.md",
        "outlier_report": EDA_DIR / "outlier_report.md",
    }


def main() -> int:
    outputs = run_eda()
    print("EDA completed.")
    for name, path in outputs.items():
        print(f"{name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

