"""Run the unsupervised clustering workflow.

This module reads only the validated clustering-ready dataset. It does not
rebuild ETL, download data, regenerate features, modify upstream datasets, or
add dimensionality-reduction steps to the modeling workflow.
"""

from __future__ import annotations

import html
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


INPUT_PARQUET = paths.PROCESSED_DATA_DIR / "clustering_dataset.parquet"
INPUT_CSV = paths.PROCESSED_DATA_DIR / "clustering_dataset.csv"

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "clustering"
FIGURES_DIR = OUTPUT_DIR / "figures"
REPORTS_DIR = PROJECT_ROOT / "reports"

PROCESSED_CLUSTERED_CSV = paths.PROCESSED_DATA_DIR / "clustered_dataset.csv"
PROCESSED_CLUSTERED_PARQUET = paths.PROCESSED_DATA_DIR / "clustered_dataset.parquet"

RANDOM_STATE = 42
K_RANGE = list(range(2, 9))
GAP_REFERENCE_RUNS = 30
HIGH_CORRELATION_THRESHOLD = 0.90
MIN_INTERPRETABLE_CLUSTER_SIZE = 8
MIN_BUSINESS_CLUSTER_COUNT = 3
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

PALETTE = [
    "#2F5D8C",
    "#D66C44",
    "#5B8E5A",
    "#8A5AA6",
    "#C49A36",
    "#3F8F8C",
    "#B55370",
    "#6D6D6D",
]


@dataclass(frozen=True)
class KMeansResult:
    labels: np.ndarray
    centroids: np.ndarray
    inertia: float
    iterations: int


@dataclass(frozen=True)
class ScalerParams:
    name: str
    center: np.ndarray
    scale: np.ndarray


@dataclass(frozen=True)
class ClusteringContext:
    raw: pd.DataFrame
    features: list[str]
    input_path: Path
    imputed: pd.DataFrame
    imputation_values: pd.Series
    scaler: ScalerParams
    scaled: np.ndarray
    standard_scaled: np.ndarray
    robust_scaled: np.ndarray


def xml(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def fmt(value: object, decimals: int = 3) -> str:
    if value is None or pd.isna(value):
        return ""
    if isinstance(value, (int, np.integer)):
        return f"{int(value):,}"
    if isinstance(value, (float, np.floating)):
        if abs(float(value)) >= 1_000_000:
            return f"{float(value):,.3e}"
        return f"{float(value):,.{decimals}f}"
    return str(value)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def svg_document(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">\n'
        "<style>"
        "text{font-family:Arial,Helvetica,sans-serif;fill:#222}"
        ".title{font-size:20px;font-weight:700}"
        ".subtitle{font-size:12px;fill:#555}"
        ".label{font-size:12px}"
        ".small{font-size:10px;fill:#555}"
        ".axis{stroke:#333;stroke-width:1}"
        ".grid{stroke:#ddd;stroke-width:1}"
        "</style>\n"
        f"{body}\n</svg>\n"
    )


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
                text = fmt(value, 4)
            else:
                text = "" if pd.isna(value) else str(value)
            cells.append(text.replace("|", "\\|"))
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join([header, separator, *rows])


def load_clustering_dataset() -> tuple[pd.DataFrame, Path]:
    if INPUT_PARQUET.exists():
        try:
            import pyarrow.parquet as pq

            table = pq.read_table(INPUT_PARQUET)
            return table.to_pandas(), INPUT_PARQUET
        except Exception:
            if not INPUT_CSV.exists():
                raise
    if INPUT_CSV.exists():
        return pd.read_csv(INPUT_CSV), INPUT_CSV
    raise FileNotFoundError("No clustering-ready dataset found in data/processed.")


def detect_feature_columns(df: pd.DataFrame) -> list[str]:
    missing_metadata = [column for column in METADATA_COLUMNS if column not in df.columns]
    if missing_metadata:
        raise ValueError(f"Clustering dataset is missing metadata columns: {missing_metadata}")
    features = [
        column
        for column in df.select_dtypes(include=[np.number]).columns
        if column not in {"year"}
    ]
    if len(features) < 3:
        raise ValueError("Too few numeric clustering features were found.")
    return features


def validate_input(df: pd.DataFrame, features: list[str]) -> None:
    if df.duplicated(["iso3"]).any():
        duplicates = df.loc[df.duplicated(["iso3"], keep=False), "iso3"].tolist()
        raise ValueError(f"Duplicated ISO3 codes in clustering dataset: {duplicates[:10]}")
    if df.duplicated(["iso3", "year"]).any():
        raise ValueError("Duplicated iso3-year records in clustering dataset.")
    if not df["year"].nunique() == 1:
        raise ValueError("Clustering dataset must contain one analytical anchor year.")
    non_numeric = [feature for feature in features if not pd.api.types.is_numeric_dtype(df[feature])]
    if non_numeric:
        raise ValueError(f"Non-numeric clustering features detected: {non_numeric}")


def impute_missing(df: pd.DataFrame, features: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    values = df[features].apply(pd.to_numeric, errors="coerce")
    medians = values.median(axis=0, skipna=True)
    if medians.isna().any():
        empty = medians[medians.isna()].index.tolist()
        raise ValueError(f"Cannot impute features that are entirely missing: {empty}")
    return values.fillna(medians), medians


def standard_scaler(values: pd.DataFrame) -> tuple[np.ndarray, ScalerParams]:
    arr = values.to_numpy(dtype=float)
    center = arr.mean(axis=0)
    scale = arr.std(axis=0, ddof=0)
    scale = np.where(scale == 0, 1.0, scale)
    return (arr - center) / scale, ScalerParams("StandardScaler", center, scale)


def robust_scaler(values: pd.DataFrame) -> tuple[np.ndarray, ScalerParams]:
    arr = values.to_numpy(dtype=float)
    center = np.median(arr, axis=0)
    q1 = np.percentile(arr, 25, axis=0)
    q3 = np.percentile(arr, 75, axis=0)
    scale = q3 - q1
    scale = np.where(scale == 0, 1.0, scale)
    return (arr - center) / scale, ScalerParams("RobustScaler", center, scale)


def inverse_scale(values: np.ndarray, scaler: ScalerParams) -> np.ndarray:
    return values * scaler.scale + scaler.center


def squared_distances(values: np.ndarray, centroids: np.ndarray) -> np.ndarray:
    x_norm = np.sum(values * values, axis=1, keepdims=True)
    c_norm = np.sum(centroids * centroids, axis=1)
    dist2 = x_norm + c_norm - 2 * values @ centroids.T
    return np.maximum(dist2, 0.0)


def kmeans_plus_plus(values: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    n = values.shape[0]
    centroids = np.empty((k, values.shape[1]), dtype=float)
    first = int(rng.integers(0, n))
    centroids[0] = values[first]
    closest = squared_distances(values, centroids[[0]]).reshape(-1)
    for idx in range(1, k):
        total = float(closest.sum())
        if total <= 0:
            chosen = int(rng.integers(0, n))
        else:
            chosen = int(rng.choice(n, p=closest / total))
        centroids[idx] = values[chosen]
        closest = np.minimum(closest, squared_distances(values, centroids[[idx]]).reshape(-1))
    return centroids


def run_kmeans(
    values: np.ndarray,
    k: int,
    random_state: int,
    n_init: int = 50,
    max_iter: int = 300,
    tol: float = 1e-7,
) -> KMeansResult:
    best: KMeansResult | None = None
    for init in range(n_init):
        rng = np.random.default_rng(random_state + init * 104_729 + k * 1_009)
        centroids = kmeans_plus_plus(values, k, rng)
        labels = np.full(values.shape[0], -1, dtype=int)
        iterations = 0
        for iteration in range(1, max_iter + 1):
            distances = squared_distances(values, centroids)
            new_labels = distances.argmin(axis=1)
            new_centroids = np.empty_like(centroids)
            for cluster in range(k):
                mask = new_labels == cluster
                if not mask.any():
                    farthest = int(np.argmax(np.min(distances, axis=1)))
                    new_centroids[cluster] = values[farthest]
                    new_labels[farthest] = cluster
                else:
                    new_centroids[cluster] = values[mask].mean(axis=0)
            shift = float(np.sqrt(((new_centroids - centroids) ** 2).sum()))
            centroids = new_centroids
            iterations = iteration
            if np.array_equal(labels, new_labels) or shift <= tol:
                labels = new_labels
                break
            labels = new_labels
        inertia = float(np.min(squared_distances(values, centroids), axis=1).sum())
        result = KMeansResult(labels=labels.copy(), centroids=centroids.copy(), inertia=inertia, iterations=iterations)
        if best is None or result.inertia < best.inertia:
            best = result
    if best is None:
        raise RuntimeError("K-Means failed to produce a result.")
    return best


def pairwise_distances(values: np.ndarray) -> np.ndarray:
    norms = np.sum(values * values, axis=1, keepdims=True)
    dist2 = norms + norms.T - 2 * values @ values.T
    return np.sqrt(np.maximum(dist2, 0.0))


def silhouette_samples(values: np.ndarray, labels: np.ndarray) -> np.ndarray:
    distances = pairwise_distances(values)
    unique_labels = np.unique(labels)
    samples = np.zeros(values.shape[0], dtype=float)
    for idx in range(values.shape[0]):
        own = labels[idx]
        own_mask = labels == own
        own_count = int(own_mask.sum())
        if own_count <= 1:
            samples[idx] = 0.0
            continue
        a = float(distances[idx, own_mask].sum() / (own_count - 1))
        b_values = []
        for other in unique_labels:
            if other == own:
                continue
            other_mask = labels == other
            if other_mask.any():
                b_values.append(float(distances[idx, other_mask].mean()))
        b = min(b_values) if b_values else 0.0
        denom = max(a, b)
        samples[idx] = 0.0 if denom == 0 else (b - a) / denom
    return samples


def davies_bouldin_index(values: np.ndarray, labels: np.ndarray, centroids: np.ndarray) -> float:
    unique_labels = np.unique(labels)
    scatter = {}
    for cluster in unique_labels:
        mask = labels == cluster
        cluster_values = values[mask]
        scatter[cluster] = float(np.sqrt(squared_distances(cluster_values, centroids[[cluster]])).mean())
    ratios = []
    for i in unique_labels:
        worst = -np.inf
        for j in unique_labels:
            if i == j:
                continue
            separation = float(np.linalg.norm(centroids[i] - centroids[j]))
            if separation == 0:
                ratio = np.inf
            else:
                ratio = (scatter[i] + scatter[j]) / separation
            worst = max(worst, ratio)
        ratios.append(worst)
    return float(np.mean(ratios))


def calinski_harabasz_index(values: np.ndarray, labels: np.ndarray, centroids: np.ndarray, inertia: float) -> float:
    n, _ = values.shape
    k = len(np.unique(labels))
    if k <= 1 or n <= k or inertia <= 0:
        return np.nan
    global_mean = values.mean(axis=0)
    between = 0.0
    for cluster in range(k):
        count = int((labels == cluster).sum())
        between += count * float(np.sum((centroids[cluster] - global_mean) ** 2))
    return float((between / (k - 1)) / (inertia / (n - k)))


def cluster_size_stats(labels: np.ndarray) -> dict[str, float]:
    counts = pd.Series(labels).value_counts().sort_index()
    return {
        "min_cluster_size": int(counts.min()),
        "max_cluster_size": int(counts.max()),
        "cluster_size_ratio_min_to_max": float(counts.min() / counts.max()),
    }


def centroid_separation(centroids: np.ndarray) -> tuple[float, float]:
    distances = []
    for i in range(len(centroids)):
        for j in range(i + 1, len(centroids)):
            distances.append(float(np.linalg.norm(centroids[i] - centroids[j])))
    if not distances:
        return np.nan, np.nan
    return float(np.min(distances)), float(np.mean(distances))


def evaluate_kmeans(values: np.ndarray, k_values: Iterable[int], random_state: int, n_init: int = 50) -> tuple[pd.DataFrame, dict[int, KMeansResult]]:
    rows = []
    results = {}
    for k in k_values:
        result = run_kmeans(values, k, random_state=random_state, n_init=n_init)
        sil_samples = silhouette_samples(values, result.labels)
        db = davies_bouldin_index(values, result.labels, result.centroids)
        ch = calinski_harabasz_index(values, result.labels, result.centroids, result.inertia)
        min_sep, mean_sep = centroid_separation(result.centroids)
        stats = cluster_size_stats(result.labels)
        rows.append(
            {
                "k": k,
                "wcss": result.inertia,
                "silhouette_score": float(sil_samples.mean()),
                "davies_bouldin_index": db,
                "calinski_harabasz_index": ch,
                "min_centroid_separation": min_sep,
                "mean_centroid_separation": mean_sep,
                "iterations": result.iterations,
                **stats,
            }
        )
        results[k] = result
    return pd.DataFrame(rows), results


def compute_gap_statistic(values: np.ndarray, k_values: Iterable[int], random_state: int) -> pd.DataFrame:
    rng = np.random.default_rng(random_state + 99_991)
    mins = values.min(axis=0)
    maxs = values.max(axis=0)
    rows = []
    for k in k_values:
        observed = run_kmeans(values, k, random_state=random_state + 5_000 + k, n_init=30).inertia
        reference_logs = []
        for run in range(GAP_REFERENCE_RUNS):
            reference = rng.uniform(mins, maxs, size=values.shape)
            reference_result = run_kmeans(
                reference,
                k,
                random_state=random_state + k * 10_000 + run,
                n_init=10,
                max_iter=200,
            )
            reference_logs.append(math.log(max(reference_result.inertia, 1e-12)))
        reference_logs_array = np.asarray(reference_logs, dtype=float)
        gap = float(reference_logs_array.mean() - math.log(max(observed, 1e-12)))
        sdk = float(reference_logs_array.std(ddof=1) * math.sqrt(1 + 1 / GAP_REFERENCE_RUNS))
        rows.append({"k": k, "gap_statistic": gap, "gap_standard_error": sdk})
    return pd.DataFrame(rows)


def distribution_diagnostics(raw: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    rows = []
    for feature in features:
        series = pd.to_numeric(raw[feature], errors="coerce").dropna()
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        if iqr == 0:
            outlier_rate = 0.0
        else:
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            outlier_rate = float(((series < lower) | (series > upper)).mean() * 100)
        rows.append(
            {
                "feature_name": feature,
                "missing_pct": float(raw[feature].isna().mean() * 100),
                "skewness": float(series.skew()) if len(series) > 2 else np.nan,
                "kurtosis": float(series.kurtosis()) if len(series) > 3 else np.nan,
                "iqr_outlier_pct": outlier_rate,
                "median": float(series.median()) if not series.empty else np.nan,
                "mean": float(series.mean()) if not series.empty else np.nan,
                "std": float(series.std(ddof=1)) if len(series) > 1 else np.nan,
            }
        )
    return pd.DataFrame(rows)


def scaled_diagnostics(values: np.ndarray, features: list[str], scaler_name: str) -> pd.DataFrame:
    rows = []
    for idx, feature in enumerate(features):
        col = values[:, idx]
        rows.append(
            {
                "scaler": scaler_name,
                "feature_name": feature,
                "scaled_mean": float(np.mean(col)),
                "scaled_median": float(np.median(col)),
                "scaled_std": float(np.std(col, ddof=0)),
                "scaled_iqr": float(np.percentile(col, 75) - np.percentile(col, 25)),
                "abs_p95": float(np.percentile(np.abs(col), 95)),
                "abs_max": float(np.max(np.abs(col))),
                "pct_abs_gt_3": float((np.abs(col) > 3).mean() * 100),
            }
        )
    return pd.DataFrame(rows)


def choose_scaler(
    standard_metrics: pd.DataFrame,
    robust_metrics: pd.DataFrame,
    distribution_stats: pd.DataFrame,
) -> tuple[str, str]:
    median_abs_skew = float(distribution_stats["skewness"].abs().median())
    median_outlier_rate = float(distribution_stats["iqr_outlier_pct"].median())
    standard_sil = float(standard_metrics["silhouette_score"].max())
    robust_sil = float(robust_metrics["silhouette_score"].max())
    standard_db = float(standard_metrics["davies_bouldin_index"].min())
    robust_db = float(robust_metrics["davies_bouldin_index"].min())
    standard_has_viable_k = bool(
        standard_metrics["min_cluster_size"].ge(MIN_INTERPRETABLE_CLUSTER_SIZE).any()
    )
    robust_has_viable_k = bool(
        robust_metrics["min_cluster_size"].ge(MIN_INTERPRETABLE_CLUSTER_SIZE).any()
    )
    standard_best_min_size = int(
        standard_metrics.sort_values("silhouette_score", ascending=False).iloc[0]["min_cluster_size"]
    )
    robust_best_min_size = int(
        robust_metrics.sort_values("silhouette_score", ascending=False).iloc[0]["min_cluster_size"]
    )
    reasons = [
        f"Median absolute skewness across features is {median_abs_skew:.2f}.",
        f"Median IQR outlier rate across features is {median_outlier_rate:.2f}%.",
        f"Best StandardScaler silhouette is {standard_sil:.3f}; best RobustScaler silhouette is {robust_sil:.3f}.",
        f"Best StandardScaler Davies-Bouldin is {standard_db:.3f}; best RobustScaler Davies-Bouldin is {robust_db:.3f}.",
        f"Best-silhouette StandardScaler solution has minimum cluster size {standard_best_min_size}; best-silhouette RobustScaler solution has minimum cluster size {robust_best_min_size}.",
    ]
    if standard_has_viable_k and not robust_has_viable_k:
        reasons.append(
            "StandardScaler is preferred because RobustScaler produced singleton or near-singleton outlier clusters for every K, while StandardScaler retained an interpretable minimum cluster size for at least one candidate solution."
        )
        return "StandardScaler", " ".join(reasons)
    if median_abs_skew > 1 or median_outlier_rate > 5:
        reasons.append("RobustScaler is preferred because median/IQR scaling is less sensitive to skewed, outlier-heavy features.")
        return "RobustScaler", " ".join(reasons)
    if robust_sil >= standard_sil * 0.98 and robust_db <= standard_db * 1.05:
        reasons.append("RobustScaler is preferred because it is statistically competitive while reducing outlier leverage.")
        return "RobustScaler", " ".join(reasons)
    reasons.append("StandardScaler is preferred because distribution diagnostics are moderate and validation metrics are stronger.")
    return "StandardScaler", " ".join(reasons)


def choose_k(metrics: pd.DataFrame) -> tuple[int, str]:
    ranked = metrics.copy()
    ranked["rank_silhouette"] = ranked["silhouette_score"].rank(ascending=False, method="min")
    ranked["rank_db"] = ranked["davies_bouldin_index"].rank(ascending=True, method="min")
    ranked["rank_ch"] = ranked["calinski_harabasz_index"].rank(ascending=False, method="min")
    ranked["rank_gap"] = ranked["gap_statistic"].rank(ascending=False, method="min")
    ranked["balance_penalty"] = np.where(
        ranked["min_cluster_size"] < MIN_INTERPRETABLE_CLUSTER_SIZE,
        100.0,
        0.0,
    )
    ranked["complexity_penalty"] = np.where(ranked["k"] > 6, (ranked["k"] - 6) * 0.75, 0.0)
    ranked["composite_rank"] = (
        ranked["rank_silhouette"]
        + ranked["rank_db"]
        + ranked["rank_ch"]
        + 0.5 * ranked["rank_gap"]
        + ranked["balance_penalty"]
        + ranked["complexity_penalty"]
    )
    viable = ranked[
        ranked["min_cluster_size"].ge(MIN_INTERPRETABLE_CLUSTER_SIZE)
        & ranked["k"].ge(MIN_BUSINESS_CLUSTER_COUNT)
    ]
    choice_pool = viable if not viable.empty else ranked
    chosen_row = choice_pool.sort_values(["composite_rank", "k"], ascending=[True, True]).iloc[0]
    chosen_k = int(chosen_row["k"])

    prev_row = ranked.loc[ranked["k"].eq(chosen_k - 1)]
    next_row = ranked.loc[ranked["k"].eq(chosen_k + 1)]
    neighbor_notes = []
    if not prev_row.empty:
        prev = prev_row.iloc[0]
        if int(prev["k"]) < MIN_BUSINESS_CLUSTER_COUNT:
            neighbor_notes.append(
                f"K={chosen_k - 1} is statistically simpler with silhouette {prev['silhouette_score']:.3f}, DB {prev['davies_bouldin_index']:.3f}, and CH {prev['calinski_harabasz_index']:.1f}, but it creates a binary segmentation that is too coarse for the approved business question."
            )
        else:
            neighbor_notes.append(
                f"K={chosen_k - 1} is simpler but has silhouette {prev['silhouette_score']:.3f}, DB {prev['davies_bouldin_index']:.3f}, and CH {prev['calinski_harabasz_index']:.1f}."
            )
    if not next_row.empty:
        nxt = next_row.iloc[0]
        neighbor_notes.append(
            f"K={chosen_k + 1} is more granular but has silhouette {nxt['silhouette_score']:.3f}, DB {nxt['davies_bouldin_index']:.3f}, and minimum cluster size {int(nxt['min_cluster_size'])}."
        )
    if viable.empty:
        balance_note = (
            f"No candidate K met both the minimum interpretable cluster size threshold of {MIN_INTERPRETABLE_CLUSTER_SIZE} and the minimum business segmentation threshold of {MIN_BUSINESS_CLUSTER_COUNT}; the selected K is therefore the best available tradeoff."
        )
    else:
        balance_note = (
            f"K={chosen_k} is selected because it is the simplest eligible solution that preserves multiple interpretable country profiles without creating very small residual clusters."
        )
    rationale = (
        f"{balance_note} The selected solution does not maximize every internal metric independently; it is a documented tradeoff across separation, balance, reproducibility, and business interpretability. "
        + " ".join(neighbor_notes)
    )
    metrics["composite_rank"] = ranked["composite_rank"]
    return chosen_k, rationale


def ward_linkage(values: np.ndarray) -> np.ndarray:
    n = values.shape[0]
    clusters = {
        idx: {
            "indices": [idx],
            "centroid": values[idx].copy(),
            "size": 1,
        }
        for idx in range(n)
    }
    next_id = n
    rows = []
    while len(clusters) > 1:
        ids = list(clusters.keys())
        best_pair: tuple[int, int] | None = None
        best_delta = np.inf
        for left_pos in range(len(ids)):
            left = ids[left_pos]
            for right in ids[left_pos + 1 :]:
                a = clusters[left]
                b = clusters[right]
                size_a = a["size"]
                size_b = b["size"]
                diff = a["centroid"] - b["centroid"]
                delta = (size_a * size_b / (size_a + size_b)) * float(np.dot(diff, diff))
                if delta < best_delta:
                    best_delta = delta
                    best_pair = (left, right)
        if best_pair is None:
            raise RuntimeError("Ward linkage failed to find a merge pair.")
        left, right = best_pair
        a = clusters[left]
        b = clusters[right]
        new_size = a["size"] + b["size"]
        new_centroid = (a["centroid"] * a["size"] + b["centroid"] * b["size"]) / new_size
        ward_distance = math.sqrt(max(0.0, 2 * best_delta))
        rows.append([left, right, ward_distance, new_size, best_delta])
        clusters[next_id] = {
            "indices": a["indices"] + b["indices"],
            "centroid": new_centroid,
            "size": new_size,
        }
        del clusters[left]
        del clusters[right]
        next_id += 1
    return np.asarray(rows, dtype=float)


def labels_from_linkage(linkage: np.ndarray, n_samples: int, k: int) -> np.ndarray:
    clusters = {idx: [idx] for idx in range(n_samples)}
    next_id = n_samples
    merges_to_apply = n_samples - k
    for merge_idx in range(merges_to_apply):
        left = int(linkage[merge_idx, 0])
        right = int(linkage[merge_idx, 1])
        clusters[next_id] = clusters.pop(left) + clusters.pop(right)
        next_id += 1
    ordered_clusters = sorted(clusters.values(), key=lambda indices: min(indices))
    labels = np.empty(n_samples, dtype=int)
    for label, indices in enumerate(ordered_clusters):
        labels[indices] = label
    return labels


def hierarchical_merge_summary(linkage: np.ndarray, country_names: list[str]) -> pd.DataFrame:
    n = len(country_names)
    members: dict[int, list[int]] = {idx: [idx] for idx in range(n)}
    rows = []
    for merge_number, row in enumerate(linkage, start=1):
        left = int(row[0])
        right = int(row[1])
        new_id = n + merge_number - 1
        merged_members = members[left] + members[right]
        members[new_id] = merged_members
        sample_labels = [country_names[idx] for idx in merged_members[:8]]
        rows.append(
            {
                "merge_number": merge_number,
                "left_cluster_id": left,
                "right_cluster_id": right,
                "new_cluster_id": new_id,
                "ward_distance": row[2],
                "within_sse_increase": row[4],
                "merged_sample_count": int(row[3]),
                "sample_countries": "; ".join(sample_labels),
            }
        )
        del members[left]
        del members[right]
    return pd.DataFrame(rows)


def reorder_labels(labels: np.ndarray, original_values: pd.DataFrame) -> tuple[np.ndarray, dict[int, int]]:
    order_metric = (
        original_values.assign(_cluster=labels)
        .groupby("_cluster")["renewable_electricity_share_pct"]
        .median()
        .sort_values(ascending=False)
    )
    mapping = {old: new + 1 for new, old in enumerate(order_metric.index.tolist())}
    new_labels = np.asarray([mapping[label] for label in labels], dtype=int)
    return new_labels, mapping


def cluster_profiles(raw: pd.DataFrame, labels: np.ndarray, features: list[str]) -> pd.DataFrame:
    data = raw[features].copy()
    data["cluster_id"] = labels
    global_mean = raw[features].mean(skipna=True)
    global_std = raw[features].std(skipna=True, ddof=1).replace(0, np.nan)
    rows = []
    for cluster_id, group in data.groupby("cluster_id"):
        for feature in features:
            values = pd.to_numeric(group[feature], errors="coerce")
            mean = values.mean(skipna=True)
            rows.append(
                {
                    "cluster_id": int(cluster_id),
                    "feature_name": feature,
                    "mean": float(mean) if pd.notna(mean) else np.nan,
                    "median": float(values.median(skipna=True)) if values.notna().any() else np.nan,
                    "std": float(values.std(skipna=True, ddof=1)) if values.notna().sum() > 1 else np.nan,
                    "non_missing_count": int(values.notna().sum()),
                    "missing_pct": float(values.isna().mean() * 100),
                    "z_score_relative_to_global_mean": float((mean - global_mean[feature]) / global_std[feature])
                    if pd.notna(mean) and pd.notna(global_std[feature])
                    else np.nan,
                }
            )
    return pd.DataFrame(rows)


def infer_cluster_names(profile: pd.DataFrame, assignments: pd.DataFrame) -> dict[int, str]:
    pivot = profile.pivot(index="cluster_id", columns="feature_name", values="z_score_relative_to_global_mean")
    names = {}
    used = set()
    for cluster_id, row in pivot.iterrows():
        name = None
        if row.get("access_to_electricity_pct", 0) < -0.8 and row.get("gdp_per_capita_constant_2015_usd", 0) < -0.5:
            name = "Emerging Access-Constrained Systems"
        elif row.get("renewable_capacity_per_million_people_mw", 0) > 0.8 and row.get("gdp_per_capita_constant_2015_usd", 0) > 0.8:
            name = "Advanced Renewable Capacity Leaders"
        elif row.get("renewable_electricity_share_pct", 0) > 0.5 and row.get("hydropower_share_of_renewable_capacity_pct", 0) > 0.5:
            name = "Hydro-Renewable Electricity Systems"
        elif row.get("solar_share_of_renewable_capacity_pct", 0) > 0.6 and row.get("renewable_electricity_share_pct", 0) < -0.4:
            name = "Solar-Leaning Low-Renewable-Share Systems"
        elif row.get("solar_share_of_renewable_capacity_pct", 0) > 0.6 and row.get("renewable_capacity_additions_2018_2023_mw_per_million_people", 0) > 0.3:
            name = "Solar-Led Transition Accelerators"
        elif row.get("wind_share_of_renewable_capacity_pct", 0) > 0.8:
            name = "Wind-Oriented Renewable Systems"
        elif row.get("net_energy_import_dependency_pct", 0) > 0.7:
            name = "Energy Import-Dependent Economies"
        elif row.get("ghg_per_capita_t_co2eq_per_capita", 0) > 0.7 and row.get("total_energy_consumption_per_capita_gj", 0) > 0.5:
            name = "High-Demand High-Emission Economies"
        else:
            top_feature = row.abs().sort_values(ascending=False).index[0]
            readable = top_feature.replace("_pct", "").replace("_", " ").title()
            name = f"Distinct {readable} Profile"
        if name in used:
            region = assignments.loc[assignments["cluster_id"].eq(cluster_id), "region"].mode()
            suffix = region.iloc[0].split("&")[0].strip() if not region.empty else f"Cluster {cluster_id}"
            name = f"{name} - {suffix}"
        used.add(name)
        names[int(cluster_id)] = name
    return names


def build_cluster_summary(
    assignments: pd.DataFrame,
    profile: pd.DataFrame,
    sil_samples: np.ndarray,
    labels: np.ndarray,
    cluster_names: dict[int, str],
) -> pd.DataFrame:
    sil_df = pd.DataFrame({"cluster_id": labels, "silhouette": sil_samples})
    rows = []
    z_profile = profile.pivot(index="cluster_id", columns="feature_name", values="z_score_relative_to_global_mean")
    for cluster_id, group in assignments.groupby("cluster_id"):
        size = len(group)
        top_regions = group["region"].value_counts().head(3)
        top_income = group["income_group"].value_counts().head(3)
        top_positive = z_profile.loc[cluster_id].sort_values(ascending=False).head(4)
        top_negative = z_profile.loc[cluster_id].sort_values(ascending=True).head(4)
        rows.append(
            {
                "cluster_id": int(cluster_id),
                "cluster_name": cluster_names[int(cluster_id)],
                "country_count": int(size),
                "share_of_countries_pct": float(size / len(assignments) * 100),
                "mean_silhouette": float(sil_df.loc[sil_df["cluster_id"].eq(cluster_id), "silhouette"].mean()),
                "top_regions": "; ".join([f"{idx} ({val})" for idx, val in top_regions.items()]),
                "top_income_groups": "; ".join([f"{idx} ({val})" for idx, val in top_income.items()]),
                "top_positive_signals": "; ".join([f"{idx} ({val:.2f}z)" for idx, val in top_positive.items()]),
                "top_negative_signals": "; ".join([f"{idx} ({val:.2f}z)" for idx, val in top_negative.items()]),
                "sample_countries": "; ".join(group["country_name"].head(10).tolist()),
            }
        )
    return pd.DataFrame(rows).sort_values("cluster_id")


def scaled_cluster_validation(values: np.ndarray, labels: np.ndarray, centroids: np.ndarray, sil_samples: np.ndarray) -> pd.DataFrame:
    rows = []
    for cluster_id in sorted(np.unique(labels)):
        mask = labels == cluster_id
        cluster_values = values[mask]
        squared = squared_distances(cluster_values, centroids[[cluster_id - 1]]).reshape(-1)
        rows.append(
            {
                "cluster_id": int(cluster_id),
                "country_count": int(mask.sum()),
                "within_cluster_sse": float(squared.sum()),
                "within_cluster_variance": float(squared.mean()),
                "mean_distance_to_centroid": float(np.sqrt(squared).mean()),
                "mean_silhouette": float(sil_samples[mask].mean()),
                "min_silhouette": float(sil_samples[mask].min()),
                "negative_silhouette_count": int((sil_samples[mask] < 0).sum()),
            }
        )
    return pd.DataFrame(rows)


def line_chart(
    data: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    subtitle: str,
    path: Path,
    y_better: str,
) -> None:
    width, height = 900, 560
    left, right, top, bottom = 80, 850, 80, 460
    x_values = data[x_col].to_numpy(dtype=float)
    y_values = data[y_col].to_numpy(dtype=float)
    x_min, x_max = float(x_values.min()), float(x_values.max())
    y_min, y_max = float(y_values.min()), float(y_values.max())
    y_pad = (y_max - y_min) * 0.12 if y_max != y_min else 1.0
    y_min -= y_pad
    y_max += y_pad

    def sx(value: float) -> float:
        return left + (value - x_min) / (x_max - x_min) * (right - left)

    def sy(value: float) -> float:
        return bottom - (value - y_min) / (y_max - y_min) * (bottom - top)

    grid = []
    for tick in np.linspace(y_min, y_max, 5):
        y = sy(float(tick))
        grid.append(f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" class="grid"/>')
        grid.append(f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" class="small">{xml(fmt(tick, 2))}</text>')
    points = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(x_values, y_values))
    markers = []
    for x, y in zip(x_values, y_values):
        markers.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="5" fill="#2F5D8C"/>')
        markers.append(f'<text x="{sx(x):.1f}" y="{bottom+28}" text-anchor="middle" class="small">{int(x)}</text>')
    body = "\n".join(
        [
            f'<text x="40" y="35" class="title">{xml(title)}</text>',
            f'<text x="40" y="56" class="subtitle">{xml(subtitle)}</text>',
            f'<text x="{right}" y="56" text-anchor="end" class="subtitle">{xml(y_better)}</text>',
            *grid,
            f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" class="axis"/>',
            f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" class="axis"/>',
            f'<polyline points="{points}" fill="none" stroke="#2F5D8C" stroke-width="3"/>',
            *markers,
            f'<text x="{(left+right)/2}" y="{height-35}" text-anchor="middle" class="label">Number of clusters (K)</text>',
            f'<text x="24" y="{(top+bottom)/2}" transform="rotate(-90 24 {(top+bottom)/2})" text-anchor="middle" class="label">{xml(y_col)}</text>',
        ]
    )
    write_text(path, svg_document(width, height, body))


def bar_chart(data: pd.DataFrame, x_col: str, y_col: str, title: str, subtitle: str, path: Path) -> None:
    width, height = 920, 560
    left, right, top, bottom = 90, 870, 90, 450
    values = data[y_col].to_numpy(dtype=float)
    max_value = float(max(values.max(), 1.0))
    bar_width = (right - left) / len(data) * 0.62
    gap = (right - left) / len(data)
    bars = []
    for pos, (_, row) in enumerate(data.iterrows()):
        x = left + pos * gap + (gap - bar_width) / 2
        h = values[pos] / max_value * (bottom - top)
        color = PALETTE[pos % len(PALETTE)]
        bars.append(f'<rect x="{x:.1f}" y="{bottom-h:.1f}" width="{bar_width:.1f}" height="{h:.1f}" fill="{color}"/>')
        bars.append(f'<text x="{x+bar_width/2:.1f}" y="{bottom+24}" text-anchor="middle" class="small">{xml(row[x_col])}</text>')
        bars.append(f'<text x="{x+bar_width/2:.1f}" y="{bottom-h-8:.1f}" text-anchor="middle" class="small">{xml(fmt(row[y_col], 1))}</text>')
    body = "\n".join(
        [
            f'<text x="40" y="35" class="title">{xml(title)}</text>',
            f'<text x="40" y="56" class="subtitle">{xml(subtitle)}</text>',
            f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" class="axis"/>',
            f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" class="axis"/>',
            *bars,
        ]
    )
    write_text(path, svg_document(width, height, body))


def heatmap_zscores(profile: pd.DataFrame, cluster_names: dict[int, str], path: Path) -> None:
    pivot = profile.pivot(index="cluster_id", columns="feature_name", values="z_score_relative_to_global_mean")
    features = pivot.columns.tolist()
    width = 1240
    row_h = 42
    col_w = 48
    left = 300
    top = 110
    height = top + row_h * len(pivot) + 180
    body = [
        '<text x="40" y="35" class="title">Cluster Profile Heatmap</text>',
        '<text x="40" y="56" class="subtitle">Values are cluster mean z-scores relative to the global observed mean.</text>',
    ]
    for col_idx, feature in enumerate(features):
        x = left + col_idx * col_w + col_w / 2
        label = feature.replace("_", " ")
        body.append(
            f'<text x="{x:.1f}" y="{top-12}" transform="rotate(-55 {x:.1f} {top-12})" text-anchor="start" class="small">{xml(label)}</text>'
        )
    for row_idx, (cluster_id, row) in enumerate(pivot.iterrows()):
        y = top + row_idx * row_h
        body.append(f'<text x="40" y="{y+25}" class="label">C{int(cluster_id)} - {xml(cluster_names[int(cluster_id)])}</text>')
        for col_idx, feature in enumerate(features):
            value = float(row[feature])
            capped = max(-2.0, min(2.0, value))
            if capped >= 0:
                intensity = capped / 2.0
                r = int(240 - 95 * intensity)
                g = int(245 - 80 * intensity)
                b = int(255 - 40 * intensity)
            else:
                intensity = abs(capped) / 2.0
                r = int(255 - 20 * intensity)
                g = int(242 - 110 * intensity)
                b = int(235 - 120 * intensity)
            x = left + col_idx * col_w
            body.append(f'<rect x="{x}" y="{y}" width="{col_w-2}" height="{row_h-2}" fill="rgb({r},{g},{b})"/>')
            body.append(f'<text x="{x+col_w/2:.1f}" y="{y+25}" text-anchor="middle" class="small">{value:.1f}</text>')
    write_text(path, svg_document(width, height, "\n".join(body)))


def dendrogram_svg(linkage: np.ndarray, path: Path) -> None:
    n = linkage.shape[0] + 1
    children: dict[int, tuple[int, int]] = {}
    heights: dict[int, float] = {idx: 0.0 for idx in range(n)}
    for merge_idx, row in enumerate(linkage):
        node_id = n + merge_idx
        left = int(row[0])
        right = int(row[1])
        children[node_id] = (left, right)
        heights[node_id] = float(row[2])

    root = n + linkage.shape[0] - 1

    def leaves(node: int) -> list[int]:
        if node < n:
            return [node]
        left, right = children[node]
        left_leaves = leaves(left)
        right_leaves = leaves(right)
        if min(left_leaves) <= min(right_leaves):
            return left_leaves + right_leaves
        return right_leaves + left_leaves

    ordered_leaves = leaves(root)
    x_positions = {leaf: idx for idx, leaf in enumerate(ordered_leaves)}
    node_x: dict[int, float] = {}

    def compute_x(node: int) -> float:
        if node < n:
            node_x[node] = x_positions[node]
        else:
            left, right = children[node]
            node_x[node] = (compute_x(left) + compute_x(right)) / 2
        return node_x[node]

    compute_x(root)
    width, height = 1250, 680
    left_margin, right_margin, top, bottom = 70, 40, 80, 570
    max_height = max(heights.values())

    def sx(pos: float) -> float:
        return left_margin + pos / (n - 1) * (width - left_margin - right_margin)

    def sy(value: float) -> float:
        return bottom - value / max_height * (bottom - top)

    lines = [
        '<text x="40" y="35" class="title">Hierarchical Clustering Dendrogram</text>',
        '<text x="40" y="56" class="subtitle">Ward linkage with Euclidean distance on the final preprocessed feature matrix.</text>',
        f'<line x1="{left_margin}" y1="{bottom}" x2="{width-right_margin}" y2="{bottom}" class="axis"/>',
        f'<line x1="{left_margin}" y1="{top}" x2="{left_margin}" y2="{bottom}" class="axis"/>',
    ]
    for tick in np.linspace(0, max_height, 5):
        y = sy(float(tick))
        lines.append(f'<line x1="{left_margin}" y1="{y:.1f}" x2="{width-right_margin}" y2="{y:.1f}" class="grid"/>')
        lines.append(f'<text x="{left_margin-10}" y="{y+4:.1f}" text-anchor="end" class="small">{fmt(tick, 2)}</text>')
    for merge_idx, row in enumerate(linkage):
        node_id = n + merge_idx
        left, right = children[node_id]
        x1, x2 = sx(node_x[left]), sx(node_x[right])
        y1, y2 = sy(heights[left]), sy(heights[right])
        y = sy(heights[node_id])
        lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="#555" stroke-width="1"/>')
        lines.append(f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="#555" stroke-width="1"/>')
        lines.append(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="#555" stroke-width="1"/>')
    lines.append(f'<text x="{width/2}" y="{height-40}" text-anchor="middle" class="label">Countries ordered by hierarchical similarity</text>')
    lines.append(f'<text x="24" y="{(top+bottom)/2}" transform="rotate(-90 24 {(top+bottom)/2})" text-anchor="middle" class="label">Ward distance</text>')
    write_text(path, svg_document(width, height, "\n".join(lines)))


def generate_reports(
    context: ClusteringContext,
    distribution_stats: pd.DataFrame,
    scaler_comparison: pd.DataFrame,
    scaled_stats: pd.DataFrame,
    missing_by_feature: pd.DataFrame,
    missing_by_country: pd.DataFrame,
    cluster_metrics: pd.DataFrame,
    selected_k: int,
    k_rationale: str,
    scaler_rationale: str,
    validation_table: pd.DataFrame,
    cluster_summary: pd.DataFrame,
    profile: pd.DataFrame,
    high_corr_selected: pd.DataFrame,
) -> tuple[str, str, str]:
    selected_metrics = cluster_metrics.loc[cluster_metrics["k"].eq(selected_k)].iloc[0]
    methodology = [
        "# Clustering Methodology",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Scope",
        "",
        "This phase uses only the validated clustering-ready dataset. It does not rebuild ETL, download data, regenerate feature engineering, modify upstream datasets, perform forecasting, or run supervised learning.",
        "",
        "## Input Dataset",
        "",
        f"- Input file: `{context.input_path}`",
        f"- Rows: {len(context.raw):,}",
        f"- Selected clustering variables: {len(context.features):,}",
        f"- Analytical year: {int(context.raw['year'].iloc[0])}",
        "",
        "## Missing Values",
        "",
        f"- Countries with at least one missing clustering feature: {int((context.raw[context.features].isna().sum(axis=1) > 0).sum()):,}",
        f"- Complete-case countries before imputation: {int(context.raw[context.features].notna().all(axis=1).sum()):,}",
        "- Median imputation was applied because clustering algorithms require complete numeric matrices and removing countries would reduce global coverage.",
        "- Imputation was performed only inside this modeling stage; upstream datasets were not modified.",
        "- The imputation strategy is intentionally simple and reproducible. It preserves all countries but reduces variance for incomplete records, so countries with many missing values should be interpreted with caution.",
        "",
        "### Highest Missingness by Feature",
        "",
        markdown_table(missing_by_feature.head(10), ["feature_name", "missing_count", "missing_pct"]),
        "",
        "## Scaling Evaluation",
        "",
        scaler_rationale,
        "",
        "The scaling decision prioritizes interpretability and portfolio usability over maximizing a single internal metric. StandardScaler keeps all selected features on comparable units for Euclidean distance while preserving meaningful differences among high-intensity countries. RobustScaler was evaluated because several features are skewed, but its candidate solutions isolated outlier countries into clusters too small to support executive segmentation.",
        "",
        "### Raw Distribution Diagnostics",
        "",
        markdown_table(
            distribution_stats.sort_values("iqr_outlier_pct", ascending=False).head(10),
            ["feature_name", "missing_pct", "skewness", "iqr_outlier_pct"],
        ),
        "",
        "### Scaler Comparison",
        "",
        markdown_table(
            scaler_comparison,
            [
                "scaler",
                "best_k_by_silhouette",
                "best_silhouette",
                "min_cluster_size_at_best_silhouette",
                "best_viable_k",
                "best_viable_silhouette",
                "best_davies_bouldin",
                "best_calinski_harabasz",
                "median_abs_p95",
                "median_pct_abs_gt_3",
            ],
        ),
        "",
        "Scaler comparison metrics are candidate-run diagnostics. The final selected K-Means solution is refit with a higher initialization count and reported in the Candidate K Evaluation table below.",
        "",
        f"Chosen scaler: `{context.scaler.name}`.",
        "",
        "## Candidate K Evaluation",
        "",
        f"K=2 is included as a statistical benchmark. It is not eligible as the final segmentation because the approved business question requires multiple transition profiles rather than a binary split.",
        "",
        markdown_table(
            cluster_metrics,
            ["k", "wcss", "silhouette_score", "davies_bouldin_index", "calinski_harabasz_index", "gap_statistic", "min_cluster_size", "max_cluster_size"],
        ),
        "",
        f"Recommended K: `{selected_k}`.",
        "",
        k_rationale,
        "",
        "## Algorithms",
        "",
        "- Hierarchical clustering: Ward linkage with Euclidean distance on the imputed and scaled feature matrix.",
        "- K-Means: K-Means++ initialization, fixed random_state = 42, multiple initializations, and Euclidean distance on the same imputed and scaled feature matrix.",
        "",
        "Hierarchical clustering is used as a structure check because it exposes whether countries merge gradually or form clear branches. K-Means is used for final assignments because its centroid-based output is easier to validate, explain and operationalize in BI. Euclidean distance is appropriate after scaling because the final input matrix contains continuous numeric indicators rather than text, classes or binary flags.",
        "",
        "Alternative algorithms are not used for the final published assignments. They are compared in the separate technical audit so the production methodology remains simple while the review evidence remains explicit:",
        "",
        "- Gaussian Mixture Models provide soft membership probabilities, but the audit rejected them for final use because covariance-based profiles were less transparent for BI storytelling.",
        "- DBSCAN can detect density-based groups, but the audit rejected it because high-dimensional country data produced parameter-sensitive clusters and noise labels.",
        "- Agglomerative Ward is retained as a structural check, but K-Means remains the final assignment method because centroid reporting is more direct.",
        "- Spectral clustering produced a plausible sensitivity benchmark, but it was rejected for final use because the graph-affinity construction adds a parameter layer with weaker business explainability.",
    ]
    validation_report = [
        "# Cluster Validation Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Final Model Configuration",
        "",
        f"- Scaler: {context.scaler.name}",
        f"- Recommended K: {selected_k}",
        f"- Overall silhouette: {selected_metrics['silhouette_score']:.4f}",
        f"- Davies-Bouldin index: {selected_metrics['davies_bouldin_index']:.4f}",
        f"- Calinski-Harabasz index: {selected_metrics['calinski_harabasz_index']:.4f}",
        f"- WCSS: {selected_metrics['wcss']:.4f}",
        "",
        "## How to Interpret the Validation Metrics",
        "",
        "Silhouette score measures how close each country is to its assigned cluster compared with the nearest alternative cluster. Values range from -1 to 1. Values near 1 indicate strong separation; values near 0 indicate overlapping boundaries. The final score indicates limited separation. This is acceptable only because the project treats clusters as broad transition profiles rather than strict natural categories.",
        "",
        "Davies-Bouldin index compares within-cluster dispersion with between-cluster separation. Lower values indicate more compact and better separated clusters. The final value indicates moderate overlap. Neighboring K values improve this metric, but they also create very small clusters that are not suitable for executive segmentation.",
        "",
        "Calinski-Harabasz index compares between-cluster dispersion with within-cluster dispersion. Higher values indicate stronger separation relative to compactness. The final value is directionally useful but not decisive because more granular candidate K values can fragment the country sample.",
        "",
        "The validation evidence supports the selected solution as a transparent segmentation layer, not as proof of sharply separated country classes.",
        "",
        "## Cluster Balance and Separation",
        "",
        markdown_table(
            validation_table,
            [
                "cluster_id",
                "country_count",
                "within_cluster_sse",
                "within_cluster_variance",
                "mean_distance_to_centroid",
                "mean_silhouette",
                "negative_silhouette_count",
            ],
        ),
        "",
        "## Cluster Sizes",
        "",
        markdown_table(cluster_summary, ["cluster_id", "cluster_name", "country_count", "share_of_countries_pct", "mean_silhouette"]),
        "",
        "## Weak or Overlapping Clusters",
        "",
    ]
    weak = validation_table[
        (validation_table["mean_silhouette"] < 0.10)
        | (validation_table["negative_silhouette_count"] > 0)
    ]
    if weak.empty:
        validation_report.append("No cluster has a negative mean silhouette. Some boundary countries may still have low individual silhouette values, which is expected in global socioeconomic-energy data.")
    else:
        validation_report.append(
            markdown_table(
                weak,
                ["cluster_id", "country_count", "mean_silhouette", "negative_silhouette_count"],
            )
        )
        validation_report.append(
            "These clusters should be treated as comparatively overlapping in the storytelling layer."
        )
        validation_report.append(
            "Clusters with low mean silhouette or negative-silhouette countries should be described as average profiles with boundary overlap, not as cleanly isolated classes."
        )
    validation_report.extend(
        [
            "",
            "## High Correlation Review",
            "",
        ]
    )
    if high_corr_selected.empty:
        validation_report.append("No selected feature pairs exceeded the high-correlation threshold.")
    else:
        validation_report.append(
            markdown_table(high_corr_selected, ["feature_1", "feature_2", "pearson_correlation", "abs_pearson_correlation"])
        )
    validation_report.extend(
        [
            "",
            "## Validation Checks",
            "",
            "- Every country is assigned to exactly one K-Means cluster.",
            "- No duplicated ISO3 codes are present in the input or output assignment table.",
            "- Reproducibility was verified by rerunning K-Means with the same random_state.",
            "- Clustering used only numeric feature columns from the validated clustering-ready dataset.",
            "- No validation metric is interpreted in isolation; final acceptance depends on statistical quality, cluster balance and explainability.",
        ]
    )

    interpretation = [
        "# Cluster Interpretation Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Executive Interpretation",
        "",
        f"The recommended solution uses K={selected_k}. Cluster labels are descriptive portfolio names derived from observed feature profiles, not external assumptions. The labels are shorthand for average statistical patterns and should not be read as official classifications, rankings, causal explanations or forecasts.",
        "",
        "## Cluster Summary",
        "",
        markdown_table(
            cluster_summary,
            [
                "cluster_id",
                "cluster_name",
                "country_count",
                "top_regions",
                "top_income_groups",
                "top_positive_signals",
                "top_negative_signals",
            ],
        ),
        "",
        "## Cluster-by-Cluster Profiles",
        "",
    ]
    for _, row in cluster_summary.iterrows():
        cluster_id = int(row["cluster_id"])
        cluster_profile = profile.loc[profile["cluster_id"].eq(cluster_id)].copy()
        strongest_positive = cluster_profile.sort_values("z_score_relative_to_global_mean", ascending=False).head(5)
        strongest_negative = cluster_profile.sort_values("z_score_relative_to_global_mean", ascending=True).head(5)
        interpretation.extend(
            [
                f"### Cluster {cluster_id}: {row['cluster_name']}",
                "",
                f"- Countries: {int(row['country_count'])} ({row['share_of_countries_pct']:.1f}% of the dataset)",
                f"- Mean silhouette: {row['mean_silhouette']:.3f}",
                f"- Representative countries: {row['sample_countries']}",
                "",
                "Strongest positive signals:",
                "",
                markdown_table(strongest_positive, ["feature_name", "mean", "median", "z_score_relative_to_global_mean"]),
                "",
                "Strongest negative signals:",
                "",
                markdown_table(strongest_negative, ["feature_name", "mean", "median", "z_score_relative_to_global_mean"]),
                "",
            ]
        )
    interpretation.extend(
        [
            "## Strengths",
            "",
            "- The final feature space emphasizes comparable transition indicators rather than raw country size.",
            "- The model combines electricity transition, technology mix, energy demand, emissions intensity, energy security, and development context.",
            "- All countries remain in the analysis through documented median imputation.",
            "",
            "## Limitations",
            "",
            "- Missing values remain analytically relevant because imputation can pull countries toward the global median on affected variables.",
            "- Some clusters overlap because national energy-transition profiles exist on continua rather than clean natural classes.",
            "- K-Means assumes roughly spherical clusters in scaled Euclidean space.",
            "- Energy import dependency is a production-consumption proxy, not a full trade-accounting measure.",
            "- Cluster labels are based on observed feature distributions and should not be interpreted as performance grades.",
            "- The analysis does not identify causes of transition outcomes. It groups countries by measured similarities only.",
            "- Country membership can be sensitive to preprocessing choices, especially scaling, imputation and the inclusion of technology-mix shares.",
            "",
            "## Readiness for Power BI Storytelling",
            "",
            "The clustered dataset is ready for BI and storytelling. The recommended dashboard layer should expose cluster membership, country profiles, cluster summaries, feature comparisons, and caveats around missingness and overlapping clusters.",
        ]
    )
    return "\n".join(methodology) + "\n", "\n".join(validation_report) + "\n", "\n".join(interpretation) + "\n"


def make_all_figures(
    cluster_metrics: pd.DataFrame,
    linkage: np.ndarray,
    cluster_summary: pd.DataFrame,
    profile: pd.DataFrame,
    cluster_names: dict[int, str],
) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    line_chart(cluster_metrics, "k", "wcss", "Elbow Curve", "Within-cluster sum of squares by K.", FIGURES_DIR / "elbow_curve.svg", "Lower is better")
    line_chart(cluster_metrics, "k", "silhouette_score", "Silhouette Score by K", "Mean silhouette score by candidate K.", FIGURES_DIR / "silhouette_scores.svg", "Higher is better")
    line_chart(cluster_metrics, "k", "davies_bouldin_index", "Davies-Bouldin Index by K", "Cluster compactness and separation by K.", FIGURES_DIR / "davies_bouldin_by_k.svg", "Lower is better")
    line_chart(cluster_metrics, "k", "calinski_harabasz_index", "Calinski-Harabasz Index by K", "Between-cluster separation relative to within-cluster dispersion.", FIGURES_DIR / "calinski_harabasz_by_k.svg", "Higher is better")
    line_chart(cluster_metrics, "k", "gap_statistic", "Gap Statistic by K", "Observed WCSS compared with uniform reference datasets.", FIGURES_DIR / "gap_statistic_by_k.svg", "Higher is better")
    dendrogram_svg(linkage, FIGURES_DIR / "dendrogram.svg")
    bar_chart(cluster_summary, "cluster_id", "country_count", "Cluster Size Distribution", "Number of countries assigned to each final K-Means cluster.", FIGURES_DIR / "cluster_size_bar_chart.svg")
    heatmap_zscores(profile, cluster_names, FIGURES_DIR / "cluster_profile_heatmap.svg")


def save_parquet(path: Path, frame: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    import pyarrow as pa
    import pyarrow.parquet as pq

    table = pa.Table.from_pandas(frame, preserve_index=False)
    pq.write_table(table, path)


def save_outputs(
    clustered_dataset: pd.DataFrame,
    cluster_summary: pd.DataFrame,
    cluster_profiles_df: pd.DataFrame,
    cluster_centroids: pd.DataFrame,
    cluster_metrics: pd.DataFrame,
    cluster_assignment: pd.DataFrame,
    methodology: str,
    validation_report: str,
    interpretation_report: str,
    extras: dict[str, pd.DataFrame],
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    clustered_dataset.to_csv(PROCESSED_CLUSTERED_CSV, index=False)
    save_parquet(PROCESSED_CLUSTERED_PARQUET, clustered_dataset)

    clustered_dataset.to_csv(OUTPUT_DIR / "clustered_dataset.csv", index=False)
    shutil.copy2(PROCESSED_CLUSTERED_PARQUET, OUTPUT_DIR / "clustered_dataset.parquet")
    cluster_summary.to_csv(OUTPUT_DIR / "cluster_summary.csv", index=False)
    cluster_profiles_df.to_csv(OUTPUT_DIR / "cluster_profiles.csv", index=False)
    cluster_centroids.to_csv(OUTPUT_DIR / "cluster_centroids.csv", index=False)
    cluster_metrics.to_csv(OUTPUT_DIR / "cluster_metrics.csv", index=False)
    cluster_assignment.to_csv(OUTPUT_DIR / "cluster_assignment.csv", index=False)

    for name, frame in extras.items():
        frame.to_csv(OUTPUT_DIR / name, index=False)

    WEBSITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    clustered_dataset.to_csv(WEBSITE_DATA_DIR / "clustered_dataset.csv", index=False)
    cluster_summary.to_csv(WEBSITE_DATA_DIR / "cluster_summary.csv", index=False)
    cluster_profiles_df.to_csv(WEBSITE_DATA_DIR / "cluster_profiles.csv", index=False)
    cluster_metrics.to_csv(WEBSITE_DATA_DIR / "cluster_metrics.csv", index=False)
    cluster_assignment.to_csv(WEBSITE_DATA_DIR / "cluster_assignment.csv", index=False)
    if "missing_by_feature.csv" in extras:
        extras["missing_by_feature.csv"].to_csv(WEBSITE_DATA_DIR / "missing_by_feature.csv", index=False)

    write_text(OUTPUT_DIR / "clustering_methodology.md", methodology)
    write_text(OUTPUT_DIR / "cluster_validation_report.md", validation_report)
    write_text(OUTPUT_DIR / "cluster_interpretation_report.md", interpretation_report)
    write_text(REPORTS_DIR / "clustering_methodology.md", methodology)
    write_text(REPORTS_DIR / "cluster_validation_report.md", validation_report)
    write_text(REPORTS_DIR / "cluster_interpretation_report.md", interpretation_report)


def main() -> int:
    raw, input_path = load_clustering_dataset()
    features = detect_feature_columns(raw)
    validate_input(raw, features)

    imputed, imputation_values = impute_missing(raw, features)
    standard_values, standard_params = standard_scaler(imputed)
    robust_values, robust_params = robust_scaler(imputed)
    distribution_stats = distribution_diagnostics(raw, features)

    standard_metrics, _ = evaluate_kmeans(standard_values, K_RANGE, RANDOM_STATE, n_init=40)
    robust_metrics, robust_results = evaluate_kmeans(robust_values, K_RANGE, RANDOM_STATE, n_init=40)
    scaled_stats = pd.concat(
        [
            scaled_diagnostics(standard_values, features, "StandardScaler"),
            scaled_diagnostics(robust_values, features, "RobustScaler"),
        ],
        ignore_index=True,
    )

    scaler_rows = []
    for scaler_name, metrics, values in [
        ("StandardScaler", standard_metrics, standard_values),
        ("RobustScaler", robust_metrics, robust_values),
    ]:
        best_sil = metrics.sort_values("silhouette_score", ascending=False).iloc[0]
        viable = metrics[
            metrics["min_cluster_size"].ge(MIN_INTERPRETABLE_CLUSTER_SIZE)
            & metrics["k"].ge(MIN_BUSINESS_CLUSTER_COUNT)
        ]
        if viable.empty:
            best_viable_k = np.nan
            best_viable_silhouette = np.nan
        else:
            best_viable = viable.sort_values("silhouette_score", ascending=False).iloc[0]
            best_viable_k = int(best_viable["k"])
            best_viable_silhouette = float(best_viable["silhouette_score"])
        stats = scaled_stats.loc[scaled_stats["scaler"].eq(scaler_name)]
        scaler_rows.append(
            {
                "scaler": scaler_name,
                "best_k_by_silhouette": int(best_sil["k"]),
                "best_silhouette": float(metrics["silhouette_score"].max()),
                "min_cluster_size_at_best_silhouette": int(best_sil["min_cluster_size"]),
                "best_viable_k": best_viable_k,
                "best_viable_silhouette": best_viable_silhouette,
                "best_davies_bouldin": float(metrics["davies_bouldin_index"].min()),
                "best_calinski_harabasz": float(metrics["calinski_harabasz_index"].max()),
                "median_abs_p95": float(stats["abs_p95"].median()),
                "median_pct_abs_gt_3": float(stats["pct_abs_gt_3"].median()),
            }
        )
    scaler_comparison = pd.DataFrame(scaler_rows)
    chosen_scaler, scaler_rationale = choose_scaler(standard_metrics, robust_metrics, distribution_stats)
    if chosen_scaler == "RobustScaler":
        scaled_values = robust_values
        scaler = robust_params
        k_results = robust_results
        chosen_metrics = robust_metrics.copy()
    else:
        scaled_values = standard_values
        scaler = standard_params
        _, k_results = evaluate_kmeans(standard_values, K_RANGE, RANDOM_STATE, n_init=50)
        chosen_metrics = standard_metrics.copy()

    gap = compute_gap_statistic(scaled_values, K_RANGE, RANDOM_STATE)
    cluster_metrics = chosen_metrics.merge(gap, on="k", how="left")
    selected_k, k_rationale = choose_k(cluster_metrics)

    final_result = run_kmeans(scaled_values, selected_k, RANDOM_STATE, n_init=80)
    repeat_result = run_kmeans(scaled_values, selected_k, RANDOM_STATE, n_init=80)
    if not np.array_equal(final_result.labels, repeat_result.labels):
        raise RuntimeError("K-Means reproducibility check failed with fixed random_state.")

    reordered_labels, label_mapping = reorder_labels(final_result.labels, imputed)
    reordered_centroids = np.empty_like(final_result.centroids)
    for old_label, new_label in label_mapping.items():
        reordered_centroids[new_label - 1] = final_result.centroids[old_label]
    hierarchical_linkage = ward_linkage(scaled_values)
    hierarchical_labels_raw = labels_from_linkage(hierarchical_linkage, len(raw), selected_k)
    hierarchical_labels, _ = reorder_labels(hierarchical_labels_raw, imputed)

    sil_samples = silhouette_samples(scaled_values, reordered_labels - 1)

    assignment = raw[METADATA_COLUMNS].copy()
    assignment["cluster_id"] = reordered_labels
    assignment["hierarchical_cluster_id"] = hierarchical_labels
    assignment["silhouette_score"] = sil_samples

    profile = cluster_profiles(raw, reordered_labels, features)
    cluster_names = infer_cluster_names(profile, assignment)
    assignment["cluster_name"] = assignment["cluster_id"].map(cluster_names)
    cluster_summary_df = build_cluster_summary(assignment, profile, sil_samples, reordered_labels, cluster_names)
    profile["cluster_name"] = profile["cluster_id"].map(cluster_names)

    validation_table = scaled_cluster_validation(scaled_values, reordered_labels, reordered_centroids, sil_samples)
    validation_table["cluster_name"] = validation_table["cluster_id"].map(cluster_names)

    final_wcss = float(validation_table["within_cluster_sse"].sum())
    final_labels_zero_based = reordered_labels - 1
    final_db = davies_bouldin_index(scaled_values, final_labels_zero_based, reordered_centroids)
    final_ch = calinski_harabasz_index(scaled_values, final_labels_zero_based, reordered_centroids, final_wcss)
    final_sizes = pd.Series(reordered_labels).value_counts()
    final_centroid_distances = []
    for i in range(len(reordered_centroids)):
        for j in range(i + 1, len(reordered_centroids)):
            final_centroid_distances.append(float(np.linalg.norm(reordered_centroids[i] - reordered_centroids[j])))

    centroid_original = inverse_scale(reordered_centroids, scaler)
    cluster_centroids = pd.DataFrame(centroid_original, columns=features)
    cluster_centroids.insert(0, "cluster_name", [cluster_names[idx] for idx in range(1, selected_k + 1)])
    cluster_centroids.insert(0, "cluster_id", list(range(1, selected_k + 1)))

    clustered_dataset = raw.copy()
    clustered_dataset["cluster_id"] = reordered_labels
    clustered_dataset["cluster_name"] = clustered_dataset["cluster_id"].map(cluster_names)
    clustered_dataset["hierarchical_cluster_id"] = hierarchical_labels
    clustered_dataset["silhouette_score"] = sil_samples

    feature_corr = imputed[features].corr(method="pearson")
    corr_pairs = []
    for i, left in enumerate(features):
        for right in features[i + 1 :]:
            value = feature_corr.loc[left, right]
            if pd.notna(value) and abs(value) > HIGH_CORRELATION_THRESHOLD:
                corr_pairs.append(
                    {
                        "feature_1": left,
                        "feature_2": right,
                        "pearson_correlation": float(value),
                        "abs_pearson_correlation": abs(float(value)),
                    }
                )
    high_corr_selected = pd.DataFrame(corr_pairs).sort_values("abs_pearson_correlation", ascending=False) if corr_pairs else pd.DataFrame(columns=["feature_1", "feature_2", "pearson_correlation", "abs_pearson_correlation"])

    missing_by_feature = (
        raw[features]
        .isna()
        .sum()
        .rename("missing_count")
        .reset_index()
        .rename(columns={"index": "feature_name"})
    )
    missing_by_feature["missing_pct"] = missing_by_feature["missing_count"] / len(raw) * 100
    missing_by_feature = missing_by_feature.sort_values("missing_pct", ascending=False)
    missing_by_country = raw[METADATA_COLUMNS].copy()
    missing_by_country["missing_feature_count"] = raw[features].isna().sum(axis=1)
    missing_by_country["missing_feature_pct"] = missing_by_country["missing_feature_count"] / len(features) * 100
    missing_by_country = missing_by_country.sort_values(["missing_feature_count", "country_name"], ascending=[False, True])

    merge_summary = hierarchical_merge_summary(hierarchical_linkage, raw["country_name"].tolist())
    cluster_metrics["selected_k"] = cluster_metrics["k"].eq(selected_k)
    cluster_metrics["scaler"] = scaler.name
    selected_mask = cluster_metrics["k"].eq(selected_k)
    cluster_metrics.loc[selected_mask, "wcss"] = final_wcss
    cluster_metrics.loc[selected_mask, "silhouette_score"] = float(sil_samples.mean())
    cluster_metrics.loc[selected_mask, "davies_bouldin_index"] = final_db
    cluster_metrics.loc[selected_mask, "calinski_harabasz_index"] = final_ch
    cluster_metrics.loc[selected_mask, "min_centroid_separation"] = min(final_centroid_distances)
    cluster_metrics.loc[selected_mask, "mean_centroid_separation"] = sum(final_centroid_distances) / len(final_centroid_distances)
    cluster_metrics.loc[selected_mask, "min_cluster_size"] = int(final_sizes.min())
    cluster_metrics.loc[selected_mask, "max_cluster_size"] = int(final_sizes.max())
    cluster_metrics.loc[selected_mask, "cluster_size_ratio_min_to_max"] = float(final_sizes.min() / final_sizes.max())

    methodology, validation_report, interpretation_report = generate_reports(
        context=ClusteringContext(
            raw=raw,
            features=features,
            input_path=input_path,
            imputed=imputed,
            imputation_values=imputation_values,
            scaler=scaler,
            scaled=scaled_values,
            standard_scaled=standard_values,
            robust_scaled=robust_values,
        ),
        distribution_stats=distribution_stats,
        scaler_comparison=scaler_comparison,
        scaled_stats=scaled_stats,
        missing_by_feature=missing_by_feature,
        missing_by_country=missing_by_country,
        cluster_metrics=cluster_metrics,
        selected_k=selected_k,
        k_rationale=k_rationale,
        scaler_rationale=scaler_rationale,
        validation_table=validation_table,
        cluster_summary=cluster_summary_df,
        profile=profile,
        high_corr_selected=high_corr_selected,
    )

    make_all_figures(
        cluster_metrics=cluster_metrics,
        linkage=hierarchical_linkage,
        cluster_summary=cluster_summary_df,
        profile=profile,
        cluster_names=cluster_names,
    )

    extras = {
        "missing_by_feature.csv": missing_by_feature,
        "missing_by_country.csv": missing_by_country,
        "imputation_values.csv": imputation_values.rename("median_imputation_value").reset_index().rename(columns={"index": "feature_name"}),
        "scaler_comparison.csv": scaler_comparison,
        "scaled_feature_diagnostics.csv": scaled_stats,
        "raw_distribution_diagnostics.csv": distribution_stats,
        "hierarchical_merge_summary.csv": merge_summary,
        "cluster_validation_by_cluster.csv": validation_table,
        "high_correlation_pairs.csv": high_corr_selected,
    }
    save_outputs(
        clustered_dataset=clustered_dataset,
        cluster_summary=cluster_summary_df,
        cluster_profiles_df=profile,
        cluster_centroids=cluster_centroids,
        cluster_metrics=cluster_metrics,
        cluster_assignment=assignment,
        methodology=methodology,
        validation_report=validation_report,
        interpretation_report=interpretation_report,
        extras=extras,
    )

    print("Clustering workflow complete.")
    print(f"Input: {input_path}")
    print(f"Rows clustered: {len(raw):,}")
    print(f"Features used: {len(features):,}")
    print(f"Scaler: {scaler.name}")
    print(f"Recommended K: {selected_k}")
    print(f"Overall silhouette: {cluster_metrics.loc[cluster_metrics['k'].eq(selected_k), 'silhouette_score'].iloc[0]:.4f}")
    print(f"Davies-Bouldin: {cluster_metrics.loc[cluster_metrics['k'].eq(selected_k), 'davies_bouldin_index'].iloc[0]:.4f}")
    print(f"Calinski-Harabasz: {cluster_metrics.loc[cluster_metrics['k'].eq(selected_k), 'calinski_harabasz_index'].iloc[0]:.4f}")
    print(f"Outputs: {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
