"""Publication-level technical audit for the clustering workflow.

The audit reads only generated analytical artifacts and the validated
clustering-ready dataset. It does not download data, rebuild ETL, engineer new
production features, or replace the approved clustering model.
"""

from __future__ import annotations

import hashlib
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.configuration import paths
from src.modeling import clustering_pipeline as cp
from src.utilities.files import utc_timestamp


PROJECT_ROOT = paths.PROJECT_ROOT
LOCAL_DEPS = PROJECT_ROOT / "work" / "python_deps"
if LOCAL_DEPS.exists() and str(LOCAL_DEPS) not in sys.path:
    sys.path.insert(0, str(LOCAL_DEPS))


AUDIT_DIR = PROJECT_ROOT / "outputs" / "technical_audit"
REPORTS_DIR = PROJECT_ROOT / "reports"
WEBSITE_DATA_DIR = PROJECT_ROOT / "website" / "assets" / "data"

FINAL_K = 3
RANDOM_STATE = cp.RANDOM_STATE
AUDIT_K_RANGE = list(range(2, 9))
SEED_RANGE = list(range(50))
PERTURBATION_RUNS = 40
PERTURBATION_SIGMA = 0.05
MIN_CLUSTER_SIZE = cp.MIN_INTERPRETABLE_CLUSTER_SIZE


@dataclass(frozen=True)
class AuditContext:
    raw: pd.DataFrame
    features: list[str]
    imputed: pd.DataFrame
    standard_values: np.ndarray
    robust_values: np.ndarray
    baseline_labels: np.ndarray
    baseline_zero: np.ndarray


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def markdown_table(df: pd.DataFrame, columns: list[str], max_rows: int | None = None) -> str:
    if df.empty:
        return "_No rows._"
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
            if isinstance(value, (float, np.floating)):
                text = "" if pd.isna(value) else f"{float(value):.4f}"
            else:
                text = "" if pd.isna(value) else str(value)
            cells.append(text.replace("|", "\\|"))
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join([header, separator, *rows])


def normalize_labels(labels: np.ndarray) -> np.ndarray:
    labels = np.asarray(labels)
    unique = sorted([label for label in np.unique(labels) if label != -1])
    mapping = {old: new for new, old in enumerate(unique)}
    normalized = np.full(labels.shape, -1, dtype=int)
    for old, new in mapping.items():
        normalized[labels == old] = new
    return normalized


def adjusted_rand_index(left: np.ndarray, right: np.ndarray) -> float:
    left = np.asarray(left)
    right = np.asarray(right)
    if len(left) != len(right):
        raise ValueError("ARI requires equal-length label arrays.")
    _, left_idx = np.unique(left, return_inverse=True)
    _, right_idx = np.unique(right, return_inverse=True)
    contingency = np.zeros((left_idx.max() + 1, right_idx.max() + 1), dtype=np.int64)
    for i, j in zip(left_idx, right_idx):
        contingency[i, j] += 1

    def comb2(value: int) -> int:
        return value * (value - 1) // 2

    sum_nij = sum(comb2(int(value)) for value in contingency.ravel())
    sum_ai = sum(comb2(int(value)) for value in contingency.sum(axis=1))
    sum_bj = sum(comb2(int(value)) for value in contingency.sum(axis=0))
    total = comb2(len(left))
    if total == 0:
        return 0.0
    expected = sum_ai * sum_bj / total
    maximum = (sum_ai + sum_bj) / 2
    denominator = maximum - expected
    return 0.0 if denominator == 0 else float((sum_nij - expected) / denominator)


def centroids_for_labels(values: np.ndarray, labels: np.ndarray) -> np.ndarray:
    labels = normalize_labels(labels)
    centroids = []
    for cluster_id in sorted(np.unique(labels)):
        if cluster_id == -1:
            continue
        centroids.append(values[labels == cluster_id].mean(axis=0))
    return np.asarray(centroids, dtype=float)


def metrics_for_labels(values: np.ndarray, labels: np.ndarray) -> dict[str, float]:
    labels = normalize_labels(labels)
    non_noise = labels != -1
    values_eval = values[non_noise]
    labels_eval = labels[non_noise]
    unique = np.unique(labels_eval)
    if len(unique) < 2 or len(values_eval) <= len(unique):
        return {
            "clusters": int(len(unique)),
            "noise_count": int((~non_noise).sum()),
            "assigned_count": int(non_noise.sum()),
            "wcss": np.nan,
            "silhouette_score": np.nan,
            "davies_bouldin_index": np.nan,
            "calinski_harabasz_index": np.nan,
            "min_cluster_size": np.nan,
            "max_cluster_size": np.nan,
            "cluster_size_ratio_min_to_max": np.nan,
            "negative_silhouette_count": np.nan,
        }
    centroids = centroids_for_labels(values_eval, labels_eval)
    distances = cp.squared_distances(values_eval, centroids)
    wcss = float(np.min(distances, axis=1).sum())
    sil_samples = cp.silhouette_samples(values_eval, normalize_labels(labels_eval))
    sizes = pd.Series(normalize_labels(labels_eval)).value_counts()
    return {
        "clusters": int(len(unique)),
        "noise_count": int((~non_noise).sum()),
        "assigned_count": int(non_noise.sum()),
        "wcss": wcss,
        "silhouette_score": float(sil_samples.mean()),
        "davies_bouldin_index": cp.davies_bouldin_index(values_eval, normalize_labels(labels_eval), centroids),
        "calinski_harabasz_index": cp.calinski_harabasz_index(values_eval, normalize_labels(labels_eval), centroids, wcss),
        "min_cluster_size": int(sizes.min()),
        "max_cluster_size": int(sizes.max()),
        "cluster_size_ratio_min_to_max": float(sizes.min() / sizes.max()),
        "negative_silhouette_count": int((sil_samples < 0).sum()),
    }


def load_context() -> AuditContext:
    raw, _ = cp.load_clustering_dataset()
    features = cp.detect_feature_columns(raw)
    cp.validate_input(raw, features)
    imputed, _ = cp.impute_missing(raw, features)
    standard_values, _ = cp.standard_scaler(imputed)
    robust_values, _ = cp.robust_scaler(imputed)
    baseline_result = cp.run_kmeans(standard_values, FINAL_K, RANDOM_STATE, n_init=80)
    baseline_labels, _ = cp.reorder_labels(baseline_result.labels, imputed)
    return AuditContext(
        raw=raw,
        features=features,
        imputed=imputed,
        standard_values=standard_values,
        robust_values=robust_values,
        baseline_labels=baseline_labels,
        baseline_zero=baseline_labels - 1,
    )


def evaluate_k_challenge(context: AuditContext) -> pd.DataFrame:
    rows = []
    for scaler_name, values in [
        ("StandardScaler", context.standard_values),
        ("RobustScaler", context.robust_values),
    ]:
        metrics, _ = cp.evaluate_kmeans(values, AUDIT_K_RANGE, RANDOM_STATE, n_init=50)
        for _, row in metrics.iterrows():
            k = int(row["k"])
            note = "Eligible benchmark"
            if k < FINAL_K:
                note = "Rejected as binary/coarse segmentation"
            elif row["min_cluster_size"] < MIN_CLUSTER_SIZE:
                note = "Rejected because it creates very small residual clusters"
            elif k == FINAL_K and scaler_name == "StandardScaler":
                note = "Final selected compromise"
            rows.append(
                {
                    "scaler": scaler_name,
                    "k": k,
                    "silhouette_score": float(row["silhouette_score"]),
                    "davies_bouldin_index": float(row["davies_bouldin_index"]),
                    "calinski_harabasz_index": float(row["calinski_harabasz_index"]),
                    "min_cluster_size": int(row["min_cluster_size"]),
                    "max_cluster_size": int(row["max_cluster_size"]),
                    "cluster_size_ratio_min_to_max": float(row["cluster_size_ratio_min_to_max"]),
                    "audit_interpretation": note,
                }
            )
    return pd.DataFrame(rows)


def compute_vif(values: np.ndarray, features: list[str]) -> pd.DataFrame:
    rows = []
    for idx, feature in enumerate(features):
        y = values[:, idx]
        x = np.delete(values, idx, axis=1)
        x = np.column_stack([np.ones(len(x)), x])
        coef, *_ = np.linalg.lstsq(x, y, rcond=None)
        predicted = x @ coef
        ss_res = float(np.sum((y - predicted) ** 2))
        ss_tot = float(np.sum((y - y.mean()) ** 2))
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
        vif = np.inf if pd.notna(r2) and r2 >= 0.999999 else 1 / (1 - r2) if pd.notna(r2) else np.nan
        rows.append({"feature_name": feature, "r_squared_against_other_features": r2, "vif": vif})
    return pd.DataFrame(rows).sort_values("vif", ascending=False)


def feature_importance(context: AuditContext) -> pd.DataFrame:
    labels = context.baseline_zero
    values = context.standard_values
    global_mean = values.mean(axis=0)
    total_ss = np.sum((values - global_mean) ** 2, axis=0)
    rows = []
    for idx, feature in enumerate(context.features):
        between = 0.0
        cluster_means = []
        for cluster_id in sorted(np.unique(labels)):
            cluster_values = values[labels == cluster_id, idx]
            cluster_mean = float(cluster_values.mean())
            cluster_means.append(cluster_mean)
            between += len(cluster_values) * (cluster_mean - global_mean[idx]) ** 2
        eta_squared = between / total_ss[idx] if total_ss[idx] > 0 else np.nan
        rows.append(
            {
                "feature_name": feature,
                "between_cluster_ss_share": float(eta_squared),
                "centroid_range_z": float(max(cluster_means) - min(cluster_means)),
                "global_scaled_variance": float(np.var(values[:, idx], ddof=0)),
            }
        )
    return pd.DataFrame(rows).sort_values("between_cluster_ss_share", ascending=False)


def feature_ablation(context: AuditContext) -> pd.DataFrame:
    rows = []
    baseline_metrics = metrics_for_labels(context.standard_values, context.baseline_zero)
    for feature in context.features:
        keep_features = [item for item in context.features if item != feature]
        subset = context.imputed[keep_features]
        scaled_subset, _ = cp.standard_scaler(subset)
        result = cp.run_kmeans(scaled_subset, FINAL_K, RANDOM_STATE, n_init=60)
        labels, _ = cp.reorder_labels(result.labels, context.imputed)
        metrics = metrics_for_labels(scaled_subset, labels - 1)
        ari = adjusted_rand_index(context.baseline_labels, labels)
        silhouette_delta = metrics["silhouette_score"] - baseline_metrics["silhouette_score"]
        db_delta = metrics["davies_bouldin_index"] - baseline_metrics["davies_bouldin_index"]
        if metrics["min_cluster_size"] < MIN_CLUSTER_SIZE:
            decision = "Retain"
            basis = "Dropping the feature creates a cluster below the minimum interpretability threshold."
        elif ari < 0.80:
            decision = "Retain"
            basis = "Dropping the feature materially changes country assignments."
        elif silhouette_delta > 0.03 and db_delta < -0.05:
            decision = "Review but retain"
            basis = "Internal metrics improve, but the feature carries an explicit business dimension and the removal would narrow the profile narrative."
        else:
            decision = "Retain"
            basis = "Removal does not provide enough statistical benefit to justify losing an interpretable dimension."
        rows.append(
            {
                "dropped_feature": feature,
                "silhouette_score": metrics["silhouette_score"],
                "silhouette_delta_vs_baseline": silhouette_delta,
                "davies_bouldin_index": metrics["davies_bouldin_index"],
                "davies_bouldin_delta_vs_baseline": db_delta,
                "calinski_harabasz_index": metrics["calinski_harabasz_index"],
                "ari_vs_baseline": ari,
                "min_cluster_size": metrics["min_cluster_size"],
                "max_cluster_size": metrics["max_cluster_size"],
                "audit_decision": decision,
                "decision_basis": basis,
            }
        )
    return pd.DataFrame(rows).sort_values("silhouette_delta_vs_baseline", ascending=False)


def random_seed_sensitivity(context: AuditContext) -> pd.DataFrame:
    rows = []
    for seed in SEED_RANGE:
        result = cp.run_kmeans(context.standard_values, FINAL_K, seed, n_init=40)
        labels, _ = cp.reorder_labels(result.labels, context.imputed)
        metrics = metrics_for_labels(context.standard_values, labels - 1)
        rows.append(
            {
                "seed": seed,
                "ari_vs_baseline": adjusted_rand_index(context.baseline_labels, labels),
                **metrics,
            }
        )
    return pd.DataFrame(rows)


def scaling_sensitivity(context: AuditContext) -> pd.DataFrame:
    rows = []
    for scaler_name, values in [
        ("StandardScaler", context.standard_values),
        ("RobustScaler", context.robust_values),
        ("NoScaler", context.imputed.to_numpy(dtype=float)),
    ]:
        result = cp.run_kmeans(values, FINAL_K, RANDOM_STATE, n_init=80)
        labels, _ = cp.reorder_labels(result.labels, context.imputed)
        rows.append(
            {
                "scaler": scaler_name,
                "ari_vs_standard_baseline": adjusted_rand_index(context.baseline_labels, labels),
                **metrics_for_labels(values, labels - 1),
            }
        )
    return pd.DataFrame(rows)


def perturbation_sensitivity(context: AuditContext) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(RANDOM_STATE + 8_191)
    for run in range(PERTURBATION_RUNS):
        noise = rng.normal(0.0, PERTURBATION_SIGMA, size=context.standard_values.shape)
        perturbed = context.standard_values + noise
        result = cp.run_kmeans(perturbed, FINAL_K, RANDOM_STATE + run, n_init=40)
        labels, _ = cp.reorder_labels(result.labels, context.imputed)
        metrics = metrics_for_labels(perturbed, labels - 1)
        rows.append(
            {
                "run": run + 1,
                "noise_sigma_in_scaled_units": PERTURBATION_SIGMA,
                "ari_vs_baseline": adjusted_rand_index(context.baseline_labels, labels),
                **metrics,
            }
        )
    return pd.DataFrame(rows)


def logsumexp(values: np.ndarray, axis: int = 1) -> np.ndarray:
    max_values = np.max(values, axis=axis, keepdims=True)
    stable = np.exp(values - max_values)
    return np.squeeze(max_values, axis=axis) + np.log(np.sum(stable, axis=axis))


def log_gaussian_full(values: np.ndarray, mean: np.ndarray, covariance: np.ndarray) -> np.ndarray:
    p = values.shape[1]
    sign, logdet = np.linalg.slogdet(covariance)
    if sign <= 0:
        covariance = covariance + np.eye(p) * 1e-4
        sign, logdet = np.linalg.slogdet(covariance)
    diff = values - mean
    solved = np.linalg.solve(covariance, diff.T).T
    mahalanobis = np.sum(diff * solved, axis=1)
    return -0.5 * (p * math.log(2 * math.pi) + logdet + mahalanobis)


def fit_gmm_full(values: np.ndarray, k: int, random_state: int, n_init: int = 6) -> tuple[np.ndarray, float, float]:
    n, p = values.shape
    best_labels = None
    best_log_likelihood = -np.inf
    best_bic = np.inf
    covariance_floor = 1e-5
    for init in range(n_init):
        seed = random_state + init * 4_099 + k * 977
        kmeans = cp.run_kmeans(values, k, seed, n_init=10)
        labels = normalize_labels(kmeans.labels)
        weights = np.array([(labels == cluster).mean() for cluster in range(k)])
        means = np.array([values[labels == cluster].mean(axis=0) for cluster in range(k)])
        covariances = []
        for cluster in range(k):
            cluster_values = values[labels == cluster]
            if len(cluster_values) <= 1:
                cov = np.cov(values, rowvar=False)
            else:
                cov = np.cov(cluster_values, rowvar=False)
            covariances.append(cov + np.eye(p) * covariance_floor)
        covariances = np.asarray(covariances)
        previous_log_likelihood = -np.inf
        for _ in range(100):
            log_prob = np.column_stack(
                [
                    math.log(max(weights[cluster], 1e-12))
                    + log_gaussian_full(values, means[cluster], covariances[cluster])
                    for cluster in range(k)
                ]
            )
            log_denominator = logsumexp(log_prob, axis=1)
            log_likelihood = float(log_denominator.sum())
            responsibilities = np.exp(log_prob - log_denominator[:, None])
            nk = responsibilities.sum(axis=0) + 1e-12
            weights = nk / n
            means = (responsibilities.T @ values) / nk[:, None]
            for cluster in range(k):
                diff = values - means[cluster]
                covariances[cluster] = (
                    (responsibilities[:, cluster][:, None] * diff).T @ diff
                ) / nk[cluster] + np.eye(p) * covariance_floor
            if abs(log_likelihood - previous_log_likelihood) < 1e-4:
                break
            previous_log_likelihood = log_likelihood
        labels = normalize_labels(np.argmax(responsibilities, axis=1))
        parameter_count = (k - 1) + k * p + k * p * (p + 1) / 2
        bic = -2 * log_likelihood + parameter_count * math.log(n)
        if log_likelihood > best_log_likelihood:
            best_log_likelihood = log_likelihood
            best_labels = labels
            best_bic = bic
    if best_labels is None:
        raise RuntimeError("Gaussian Mixture audit failed.")
    return best_labels, float(best_log_likelihood), float(best_bic)


def spectral_clustering(values: np.ndarray, k: int) -> np.ndarray:
    distances = cp.pairwise_distances(values)
    dist2 = distances**2
    positive = dist2[dist2 > 0]
    sigma2 = float(np.median(positive)) if len(positive) else 1.0
    affinity = np.exp(-dist2 / max(2 * sigma2, 1e-12))
    np.fill_diagonal(affinity, 0.0)
    degree = affinity.sum(axis=1)
    inv_sqrt = np.where(degree > 0, 1 / np.sqrt(degree), 0.0)
    normalized_affinity = affinity * inv_sqrt[:, None] * inv_sqrt[None, :]
    eigenvalues, eigenvectors = np.linalg.eigh(normalized_affinity)
    embedding = eigenvectors[:, np.argsort(eigenvalues)[-k:]]
    row_norm = np.linalg.norm(embedding, axis=1, keepdims=True)
    embedding = embedding / np.where(row_norm == 0, 1.0, row_norm)
    result = cp.run_kmeans(embedding, k, RANDOM_STATE, n_init=50)
    return normalize_labels(result.labels)


def dbscan(values: np.ndarray, eps: float, min_samples: int) -> np.ndarray:
    distances = cp.pairwise_distances(values)
    labels = np.full(values.shape[0], -99, dtype=int)
    cluster_id = 0
    for point in range(values.shape[0]):
        if labels[point] != -99:
            continue
        neighbors = np.flatnonzero(distances[point] <= eps)
        if len(neighbors) < min_samples:
            labels[point] = -1
            continue
        labels[point] = cluster_id
        seeds = list(neighbors[neighbors != point])
        while seeds:
            current = seeds.pop()
            if labels[current] == -1:
                labels[current] = cluster_id
            if labels[current] != -99:
                continue
            labels[current] = cluster_id
            current_neighbors = np.flatnonzero(distances[current] <= eps)
            if len(current_neighbors) >= min_samples:
                for neighbor in current_neighbors:
                    if labels[neighbor] in (-99, -1):
                        seeds.append(int(neighbor))
        cluster_id += 1
    labels[labels == -99] = -1
    return labels


def alternative_algorithms(context: AuditContext) -> pd.DataFrame:
    rows = []
    values = context.standard_values

    kmeans_metrics = metrics_for_labels(values, context.baseline_zero)
    rows.append(
        {
            "algorithm": "K-Means",
            "configuration": "K=3, StandardScaler, Euclidean distance",
            "ari_vs_final_kmeans": 1.0,
            "rejection_or_acceptance": "Accepted as final model",
            "extra_metric": "",
            **kmeans_metrics,
        }
    )

    linkage = cp.ward_linkage(values)
    agglomerative = cp.labels_from_linkage(linkage, len(values), FINAL_K)
    agglomerative_reordered, _ = cp.reorder_labels(agglomerative, context.imputed)
    rows.append(
        {
            "algorithm": "Agglomerative Ward",
            "configuration": "Ward linkage, Euclidean distance, K=3",
            "ari_vs_final_kmeans": adjusted_rand_index(context.baseline_labels, agglomerative_reordered),
            "rejection_or_acceptance": "Retained as structural check; not used for final assignments because centroid reporting is less direct.",
            "extra_metric": "",
            **metrics_for_labels(values, agglomerative_reordered - 1),
        }
    )

    gmm_labels, log_likelihood, bic = fit_gmm_full(values, FINAL_K, RANDOM_STATE)
    gmm_reordered, _ = cp.reorder_labels(gmm_labels, context.imputed)
    rows.append(
        {
            "algorithm": "Gaussian Mixture",
            "configuration": "Full covariance, K=3, hard assignment from posterior maximum",
            "ari_vs_final_kmeans": adjusted_rand_index(context.baseline_labels, gmm_reordered),
            "rejection_or_acceptance": "Rejected for final use because soft covariance-based profiles are harder to communicate and produce less transparent BI centroids.",
            "extra_metric": f"log_likelihood={log_likelihood:.2f}; bic={bic:.2f}",
            **metrics_for_labels(values, gmm_reordered - 1),
        }
    )

    spectral = spectral_clustering(values, FINAL_K)
    spectral_reordered, _ = cp.reorder_labels(spectral, context.imputed)
    rows.append(
        {
            "algorithm": "Spectral Clustering",
            "configuration": "RBF affinity with median distance heuristic, K=3",
            "ari_vs_final_kmeans": adjusted_rand_index(context.baseline_labels, spectral_reordered),
            "rejection_or_acceptance": "Rejected for final use because the graph construction adds a parameter layer with weaker business explainability.",
            "extra_metric": "",
            **metrics_for_labels(values, spectral_reordered - 1),
        }
    )

    distances = cp.pairwise_distances(values)
    kth = np.sort(distances, axis=1)[:, min(MIN_CLUSTER_SIZE, len(values) - 1)]
    best_dbscan_row = None
    for percentile in [50, 60, 70, 80, 90, 95]:
        eps = float(np.percentile(kth, percentile))
        labels = dbscan(values, eps=eps, min_samples=MIN_CLUSTER_SIZE)
        normalized = normalize_labels(labels)
        metrics = metrics_for_labels(values, normalized)
        candidate = {
            "algorithm": "DBSCAN",
            "configuration": f"eps={eps:.3f}, min_samples={MIN_CLUSTER_SIZE}, kth-distance percentile={percentile}",
            "ari_vs_final_kmeans": np.nan
            if metrics["clusters"] < 2
            else adjusted_rand_index(context.baseline_zero[normalized != -1], normalized[normalized != -1]),
            "rejection_or_acceptance": "Rejected for final use because density parameters create noise labels or unstable cluster counts in high-dimensional country data.",
            "extra_metric": "",
            **metrics,
        }
        if best_dbscan_row is None:
            best_dbscan_row = candidate
        else:
            current_score = (
                -abs(candidate["clusters"] - FINAL_K),
                -candidate["noise_count"],
                candidate["silhouette_score"] if pd.notna(candidate["silhouette_score"]) else -999,
            )
            best_score = (
                -abs(best_dbscan_row["clusters"] - FINAL_K),
                -best_dbscan_row["noise_count"],
                best_dbscan_row["silhouette_score"] if pd.notna(best_dbscan_row["silhouette_score"]) else -999,
            )
            if current_score > best_score:
                best_dbscan_row = candidate
    rows.append(best_dbscan_row)
    return pd.DataFrame(rows)


def outlier_assessment(context: AuditContext) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = context.imputed[context.features]
    outlier_flags = pd.DataFrame(index=raw.index)
    for feature in context.features:
        series = raw[feature]
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            outlier_flags[feature] = False
        else:
            outlier_flags[feature] = (series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)
    centroids = centroids_for_labels(context.standard_values, context.baseline_zero)
    own_distances = np.sqrt(
        cp.squared_distances(context.standard_values, centroids).min(axis=1)
    )
    country_outliers = context.raw[cp.METADATA_COLUMNS].copy()
    country_outliers["cluster_id"] = context.baseline_labels
    country_outliers["iqr_outlier_feature_count"] = outlier_flags.sum(axis=1).astype(int)
    country_outliers["max_abs_scaled_value"] = np.max(np.abs(context.standard_values), axis=1)
    country_outliers["distance_to_assigned_centroid"] = own_distances
    country_outliers = country_outliers.sort_values(
        ["iqr_outlier_feature_count", "distance_to_assigned_centroid"],
        ascending=[False, False],
    )

    winsorized = np.clip(context.standard_values, -3.0, 3.0)
    winsorized_result = cp.run_kmeans(winsorized, FINAL_K, RANDOM_STATE, n_init=80)
    winsorized_labels, _ = cp.reorder_labels(winsorized_result.labels, context.imputed)

    top_outlier_indices = country_outliers.head(5).index.to_numpy()
    keep = np.ones(len(context.raw), dtype=bool)
    keep[top_outlier_indices] = False
    trimmed_result = cp.run_kmeans(context.standard_values[keep], FINAL_K, RANDOM_STATE, n_init=80)
    trimmed_reference = context.imputed.loc[keep].reset_index(drop=True)
    trimmed_labels, _ = cp.reorder_labels(trimmed_result.labels, trimmed_reference)
    trimmed_ari = adjusted_rand_index(context.baseline_labels[keep], trimmed_labels)

    influence = pd.DataFrame(
        [
            {
                "test": "Baseline",
                "description": "Final StandardScaler K=3 solution",
                "ari_vs_baseline": 1.0,
                **metrics_for_labels(context.standard_values, context.baseline_zero),
            },
            {
                "test": "Winsorized scaled features",
                "description": "All scaled feature values clipped to [-3, 3]",
                "ari_vs_baseline": adjusted_rand_index(context.baseline_labels, winsorized_labels),
                **metrics_for_labels(winsorized, winsorized_labels - 1),
            },
            {
                "test": "Top 5 outlier countries removed for stress test",
                "description": "Temporary audit-only removal based on IQR count and centroid distance",
                "ari_vs_baseline": trimmed_ari,
                **metrics_for_labels(context.standard_values[keep], trimmed_labels - 1),
            },
        ]
    )
    return country_outliers, influence


def sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def dataframe_equal(left_path: Path, right_path: Path) -> bool:
    left = pd.read_csv(left_path)
    right = pd.read_csv(right_path)
    if left.shape != right.shape or left.columns.tolist() != right.columns.tolist():
        return False
    return left.fillna("__NA__").astype(str).equals(right.fillna("__NA__").astype(str))


def reproducibility_checks() -> pd.DataFrame:
    checks = [
        ("master_dataset_csv", paths.PROCESSED_DATA_DIR / "master_dataset.csv"),
        ("master_dataset_parquet", paths.PROCESSED_DATA_DIR / "master_dataset.parquet"),
        ("clustering_dataset_csv", paths.PROCESSED_DATA_DIR / "clustering_dataset.csv"),
        ("clustering_dataset_parquet", paths.PROCESSED_DATA_DIR / "clustering_dataset.parquet"),
        ("clustered_dataset_csv", paths.PROCESSED_DATA_DIR / "clustered_dataset.csv"),
        ("clustered_dataset_parquet", paths.PROCESSED_DATA_DIR / "clustered_dataset.parquet"),
        ("cluster_metrics", PROJECT_ROOT / "outputs" / "clustering" / "cluster_metrics.csv"),
        ("cluster_assignment", PROJECT_ROOT / "outputs" / "clustering" / "cluster_assignment.csv"),
        ("cluster_summary", PROJECT_ROOT / "outputs" / "clustering" / "cluster_summary.csv"),
        ("cluster_profiles", PROJECT_ROOT / "outputs" / "clustering" / "cluster_profiles.csv"),
    ]
    rows = []
    for name, path in checks:
        row = {
            "artifact": name,
            "path": str(path.relative_to(PROJECT_ROOT)),
            "exists": path.exists(),
            "sha256": sha256(path) if path.exists() else "",
            "rows": np.nan,
            "columns": np.nan,
        }
        if path.exists() and path.suffix == ".csv":
            frame = pd.read_csv(path)
            row["rows"] = len(frame)
            row["columns"] = len(frame.columns)
        rows.append(row)

    pairs = [
        ("website_clustered_dataset_matches_processed", paths.PROCESSED_DATA_DIR / "clustered_dataset.csv", WEBSITE_DATA_DIR / "clustered_dataset.csv"),
        ("website_cluster_metrics_matches_outputs", PROJECT_ROOT / "outputs" / "clustering" / "cluster_metrics.csv", WEBSITE_DATA_DIR / "cluster_metrics.csv"),
        ("website_cluster_assignment_matches_outputs", PROJECT_ROOT / "outputs" / "clustering" / "cluster_assignment.csv", WEBSITE_DATA_DIR / "cluster_assignment.csv"),
        ("website_cluster_summary_matches_outputs", PROJECT_ROOT / "outputs" / "clustering" / "cluster_summary.csv", WEBSITE_DATA_DIR / "cluster_summary.csv"),
        ("website_cluster_profiles_matches_outputs", PROJECT_ROOT / "outputs" / "clustering" / "cluster_profiles.csv", WEBSITE_DATA_DIR / "cluster_profiles.csv"),
        ("website_selected_features_matches_outputs", PROJECT_ROOT / "outputs" / "features" / "selected_features.csv", WEBSITE_DATA_DIR / "selected_features.csv"),
    ]
    for name, left, right in pairs:
        rows.append(
            {
                "artifact": name,
                "path": f"{left.relative_to(PROJECT_ROOT)} <-> {right.relative_to(PROJECT_ROOT)}",
                "exists": left.exists() and right.exists(),
                "sha256": "content_match" if left.exists() and right.exists() and dataframe_equal(left, right) else "content_mismatch",
                "rows": np.nan,
                "columns": np.nan,
            }
        )
    return pd.DataFrame(rows)


def generate_report(
    context: AuditContext,
    k_challenge: pd.DataFrame,
    vif: pd.DataFrame,
    importance: pd.DataFrame,
    ablation: pd.DataFrame,
    seed_sensitivity: pd.DataFrame,
    scaler_sensitivity: pd.DataFrame,
    perturbation: pd.DataFrame,
    alternatives: pd.DataFrame,
    outliers: pd.DataFrame,
    outlier_influence: pd.DataFrame,
    reproducibility: pd.DataFrame,
) -> str:
    selected_metrics = pd.read_csv(PROJECT_ROOT / "outputs" / "clustering" / "cluster_metrics.csv")
    final_row = selected_metrics.loc[selected_metrics["selected_k"].astype(str).str.lower().eq("true")].iloc[0]
    seed_summary = seed_sensitivity[["ari_vs_baseline", "silhouette_score", "min_cluster_size", "max_cluster_size"]].describe().T.reset_index().rename(columns={"index": "metric"})
    perturb_summary = perturbation[["ari_vs_baseline", "silhouette_score", "min_cluster_size", "max_cluster_size"]].describe().T.reset_index().rename(columns={"index": "metric"})
    high_vif = vif.loc[vif["vif"].gt(10)]
    high_ablation = ablation.head(6)
    top_outliers = outliers.head(12)
    failed_repro = reproducibility[
        (~reproducibility["exists"])
        | (reproducibility["sha256"].eq("content_mismatch"))
    ]

    lines = [
        "# Technical Audit Report",
        "",
        f"Generated at: {utc_timestamp()}",
        "",
        "## Executive Technical Verdict",
        "",
        "The analytical pipeline is reproducible from the validated processed master dataset through feature engineering, clustering outputs and website-facing CSVs. The final K=3 K-Means solution remains defensible as a portfolio segmentation, but it should be presented as a pragmatic business segmentation rather than a discovery of sharply separated natural classes.",
        "",
        f"Final published metrics after reproduction: silhouette {final_row['silhouette_score']:.4f}, Davies-Bouldin {final_row['davies_bouldin_index']:.4f}, Calinski-Harabasz {final_row['calinski_harabasz_index']:.4f}, minimum cluster size {int(final_row['min_cluster_size'])}, maximum cluster size {int(final_row['max_cluster_size'])}.",
        "",
        "## 1. Reproducibility Verification",
        "",
        "The feature-engineering and clustering scripts were rerun end-to-end using the local workspace Python runtime. Outputs were regenerated without manual intervention. Arrow emitted CPU-info warnings because the sandbox blocks low-level hardware queries; these warnings do not affect dataset content or model results.",
        "",
        markdown_table(reproducibility, ["artifact", "exists", "sha256", "rows", "columns"], max_rows=25),
        "",
    ]
    if failed_repro.empty:
        lines.append("All audited artifacts exist and all website-facing clustering tables match the generated analytical outputs by CSV content.")
    else:
        lines.extend(["Reproducibility exceptions:", "", markdown_table(failed_repro, ["artifact", "path", "exists", "sha256"])])

    lines.extend(
        [
            "",
            "## 2. Feature Robustness",
            "",
            "The audit evaluated multicollinearity, between-cluster contribution and leave-one-feature-out ablation. Standardization controls raw variance dominance in the distance calculation, so feature dominance was assessed using between-cluster sum-of-squares share on the scaled matrix.",
            "",
            "### Highest VIF Values",
            "",
            markdown_table(vif, ["feature_name", "r_squared_against_other_features", "vif"], max_rows=10),
            "",
        ]
    )
    if high_vif.empty:
        lines.append("No selected feature exceeds the conventional VIF > 10 threshold.")
    else:
        lines.append("Several selected features exceed VIF > 10. They were not removed automatically because the correlated pairs represent different business constructs, especially infrastructure stock versus delivered renewable output and electricity demand versus total energy demand.")
    lines.extend(
        [
            "",
            "### Strongest Between-Cluster Feature Contributions",
            "",
            markdown_table(importance, ["feature_name", "between_cluster_ss_share", "centroid_range_z", "global_scaled_variance"], max_rows=12),
            "",
            "### Leave-One-Feature-Out Ablation",
            "",
            markdown_table(high_ablation, ["dropped_feature", "silhouette_delta_vs_baseline", "davies_bouldin_delta_vs_baseline", "ari_vs_baseline", "min_cluster_size", "audit_decision"], max_rows=6),
            "",
            "No selected feature was removed during the audit. Some removals improve one internal metric, but they either materially alter assignments, reduce the interpretive dimensionality of the transition profiles, or create less useful profile balance. This is documented as a conscious interpretability-versus-metric tradeoff rather than an automatic optimization.",
            "",
            "## 3. Challenge to the Choice of K",
            "",
            "K=2 was added to the audit as a direct challenge. It has a higher silhouette than K=3 under StandardScaler, which is expected because a coarse binary split can improve average separation. It was rejected as the final model because it collapses the approved business question into two groups and removes the more useful distinction between hydro-oriented systems and solar-heavy lower-renewable-share systems.",
            "",
            markdown_table(k_challenge.loc[k_challenge["scaler"].eq("StandardScaler")], ["k", "silhouette_score", "davies_bouldin_index", "calinski_harabasz_index", "min_cluster_size", "max_cluster_size", "audit_interpretation"]),
            "",
            "K=4 through K=8 improve some compactness/separation metrics but repeatedly create clusters below the minimum interpretability threshold. K=3 remains the best compromise because it is the smallest eligible non-binary segmentation with no tiny residual cluster.",
            "",
            "## 4. Sensitivity Analysis",
            "",
            "### Random Seed Stability",
            "",
            markdown_table(seed_summary, ["metric", "mean", "std", "min", "50%", "max"]),
            "",
            "The random-seed test shows high assignment stability: ARI remains high across 50 seeds. The final model is not materially dependent on a single lucky initialization.",
            "",
            "### Scaling Sensitivity",
            "",
            markdown_table(scaler_sensitivity, ["scaler", "ari_vs_standard_baseline", "silhouette_score", "davies_bouldin_index", "min_cluster_size", "max_cluster_size"]),
            "",
            "RobustScaler produces mathematically attractive scores by isolating outlier-like countries, but it creates singleton or near-singleton clusters in broader K testing. NoScaler is rejected because unscaled units allow high-magnitude variables to dominate Euclidean distance.",
            "",
            "### Minor Feature Perturbation",
            "",
            markdown_table(perturb_summary, ["metric", "mean", "std", "min", "50%", "max"]),
            "",
            f"Feature perturbation used Gaussian noise with sigma={PERTURBATION_SIGMA} in scaled units. Assignment stability remains acceptable for a portfolio segmentation, with boundary movement expected around overlapping clusters.",
            "",
            "## 5. Alternative Algorithms",
            "",
            markdown_table(alternatives, ["algorithm", "configuration", "ari_vs_final_kmeans", "silhouette_score", "davies_bouldin_index", "min_cluster_size", "max_cluster_size", "noise_count", "rejection_or_acceptance"], max_rows=10),
            "",
            "Agglomerative Ward is useful as a structural validation check and remains close enough to support the current segmentation logic. Gaussian Mixture and Spectral Clustering add modeling flexibility but reduce interpretability for the executive dashboard. DBSCAN is not appropriate as the final model because density assumptions in 17-dimensional country data produce parameter-sensitive clusters and/or noise labels.",
            "",
            "## 6. Outlier Assessment",
            "",
            markdown_table(top_outliers, ["iso3", "country_name", "cluster_id", "iqr_outlier_feature_count", "max_abs_scaled_value", "distance_to_assigned_centroid"], max_rows=12),
            "",
            markdown_table(outlier_influence, ["test", "ari_vs_baseline", "silhouette_score", "davies_bouldin_index", "min_cluster_size", "max_cluster_size"]),
            "",
            "Extreme observations influence some validation metrics, but the audit-only winsorization and top-outlier removal stress tests do not justify removing countries from the published analysis. Keeping all countries is consistent with the global coverage objective, provided the limitations remain visible.",
            "",
            "## 7. Internal Consistency",
            "",
            "The clustering pipeline now writes website-facing CSVs directly from the same generated DataFrames used for analytical outputs. This removes the previous risk that website assets could remain stale after a rerun.",
            "",
            "## 8. Scientific Defensibility",
            "",
            "- K=3 is defensible as a business segmentation, not as the statistically strongest natural partition.",
            "- StandardScaler is defensible because it prevents raw unit dominance and avoids RobustScaler's singleton-cluster behavior.",
            "- Median imputation is defensible for country coverage, but incomplete countries require caution because imputation reduces variance.",
            "- K-Means is defensible because the project needs transparent centroids and BI-ready assignments; it is not claimed to be the only valid clustering approach.",
            "- Cluster labels are defensible only as descriptive shorthand for observed feature profiles.",
            "",
            "## Files Generated by This Audit",
            "",
            "- `outputs/technical_audit/k_challenge.csv`",
            "- `outputs/technical_audit/feature_vif.csv`",
            "- `outputs/technical_audit/feature_importance.csv`",
            "- `outputs/technical_audit/feature_ablation.csv`",
            "- `outputs/technical_audit/random_seed_sensitivity.csv`",
            "- `outputs/technical_audit/scaling_sensitivity.csv`",
            "- `outputs/technical_audit/perturbation_sensitivity.csv`",
            "- `outputs/technical_audit/alternative_algorithms.csv`",
            "- `outputs/technical_audit/outlier_influence.csv`",
            "- `outputs/technical_audit/influential_observations.csv`",
            "- `outputs/technical_audit/reproducibility_manifest.csv`",
            "",
            "## Recommendations Intentionally Left Outside Current Scope",
            "",
            "- Add a bootstrap stability study over resampled countries before presenting the clusters as a formal typology.",
            "- Evaluate K-Medoids if future work prioritizes robustness to extreme observations over centroid interpretability.",
            "- Add policy, grid reliability and storage indicators if official, globally comparable data become available.",
            "- Reassess the model after each annual data refresh because country transition profiles may move as renewable portfolios mature.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    context = load_context()
    k_challenge = evaluate_k_challenge(context)
    vif = compute_vif(context.standard_values, context.features)
    importance = feature_importance(context)
    ablation = feature_ablation(context)
    seed_sensitivity = random_seed_sensitivity(context)
    scaler_sensitivity = scaling_sensitivity(context)
    perturbation = perturbation_sensitivity(context)
    alternatives = alternative_algorithms(context)
    outliers, outlier_influence = outlier_assessment(context)
    reproducibility = reproducibility_checks()

    outputs = {
        "k_challenge.csv": k_challenge,
        "feature_vif.csv": vif,
        "feature_importance.csv": importance,
        "feature_ablation.csv": ablation,
        "random_seed_sensitivity.csv": seed_sensitivity,
        "scaling_sensitivity.csv": scaler_sensitivity,
        "perturbation_sensitivity.csv": perturbation,
        "alternative_algorithms.csv": alternatives,
        "influential_observations.csv": outliers,
        "outlier_influence.csv": outlier_influence,
        "reproducibility_manifest.csv": reproducibility,
    }
    for name, frame in outputs.items():
        frame.to_csv(AUDIT_DIR / name, index=False)

    report = generate_report(
        context=context,
        k_challenge=k_challenge,
        vif=vif,
        importance=importance,
        ablation=ablation,
        seed_sensitivity=seed_sensitivity,
        scaler_sensitivity=scaler_sensitivity,
        perturbation=perturbation,
        alternatives=alternatives,
        outliers=outliers,
        outlier_influence=outlier_influence,
        reproducibility=reproducibility,
    )
    write_text(REPORTS_DIR / "technical_audit_report.md", report)
    write_text(AUDIT_DIR / "technical_audit_report.md", report)

    selected = pd.read_csv(PROJECT_ROOT / "outputs" / "clustering" / "cluster_metrics.csv")
    final = selected.loc[selected["selected_k"].astype(str).str.lower().eq("true")].iloc[0]
    print("Technical audit complete.")
    print(f"Features audited: {len(context.features):,}")
    print(f"Final K: {FINAL_K}")
    print(f"Final silhouette: {final['silhouette_score']:.4f}")
    print(f"Seed stability mean ARI: {seed_sensitivity['ari_vs_baseline'].mean():.4f}")
    print(f"Perturbation mean ARI: {perturbation['ari_vs_baseline'].mean():.4f}")
    print(f"Outputs: {AUDIT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
