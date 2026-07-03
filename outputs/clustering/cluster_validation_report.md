# Cluster Validation Report

Generated at: 2026-06-27T20:02:40+00:00

## Final Model Configuration

- Scaler: StandardScaler
- Recommended K: 3
- Overall silhouette: 0.1693
- Davies-Bouldin index: 1.7976
- Calinski-Harabasz index: 33.5993
- WCSS: 2807.4320

## How to Interpret the Validation Metrics

Silhouette score measures how close each country is to its assigned cluster compared with the nearest alternative cluster. Values range from -1 to 1. Values near 1 indicate strong separation; values near 0 indicate overlapping boundaries. The final score indicates limited separation. This is acceptable only because the project treats clusters as broad transition profiles rather than strict natural categories.

Davies-Bouldin index compares within-cluster dispersion with between-cluster separation. Lower values indicate more compact and better separated clusters. The final value indicates moderate overlap. Neighboring K values improve this metric, but they also create very small clusters that are not suitable for executive segmentation.

Calinski-Harabasz index compares between-cluster dispersion with within-cluster dispersion. Higher values indicate stronger separation relative to compactness. The final value is directionally useful but not decisive because more granular candidate K values can fragment the country sample.

The validation evidence supports the selected solution as a transparent segmentation layer, not as proof of sharply separated country classes.

## Cluster Balance and Separation

| cluster_id | country_count | within_cluster_sse | within_cluster_variance | mean_distance_to_centroid | mean_silhouette | negative_silhouette_count |
| --- | --- | --- | --- | --- | --- | --- |
| 1.0000 | 23.0000 | 646.8812 | 28.1253 | 4.3455 | 0.0456 | 7.0000 |
| 2.0000 | 91.0000 | 857.0052 | 9.4176 | 2.7677 | 0.2137 | 0.0000 |
| 3.0000 | 103.0000 | 1,303.5456 | 12.6558 | 2.9323 | 0.1577 | 6.0000 |

## Cluster Sizes

| cluster_id | cluster_name | country_count | share_of_countries_pct | mean_silhouette |
| --- | --- | --- | --- | --- |
| 1 | Advanced Renewable Capacity Leaders | 23 | 10.5991 | 0.0456 |
| 2 | Hydro-Renewable Electricity Systems | 91 | 41.9355 | 0.2137 |
| 3 | Solar-Leaning Low-Renewable-Share Systems | 103 | 47.4654 | 0.1577 |

## Weak or Overlapping Clusters

| cluster_id | country_count | mean_silhouette | negative_silhouette_count |
| --- | --- | --- | --- |
| 1.0000 | 23.0000 | 0.0456 | 7.0000 |
| 3.0000 | 103.0000 | 0.1577 | 6.0000 |
These clusters should be treated as comparatively overlapping in the storytelling layer.
Clusters with low mean silhouette or negative-silhouette countries should be described as average profiles with boundary overlap, not as cleanly isolated classes.

## High Correlation Review

No selected feature pairs exceeded the high-correlation threshold.

## Validation Checks

- Every country is assigned to exactly one K-Means cluster.
- No duplicated ISO3 codes are present in the input or output assignment table.
- Reproducibility was verified by rerunning K-Means with the same random_state.
- Clustering used only numeric feature columns from the validated clustering-ready dataset.
- No validation metric is interpreted in isolation; final acceptance depends on statistical quality, cluster balance and explainability.
