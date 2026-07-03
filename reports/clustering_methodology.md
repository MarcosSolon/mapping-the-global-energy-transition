# Clustering Methodology

Generated at: 2026-06-27T20:02:40+00:00

## Scope

This phase uses only the validated clustering-ready dataset. It does not rebuild ETL, download data, regenerate feature engineering, modify upstream datasets, perform forecasting, or run supervised learning.

## Input Dataset

- Input file: `/Users/marcossolon/Documents/Codex/2026-06-26/role-you-are-a-senior-data/data/processed/clustering_dataset.parquet`
- Rows: 217
- Selected clustering variables: 17
- Analytical year: 2023

## Missing Values

- Countries with at least one missing clustering feature: 49
- Complete-case countries before imputation: 168
- Median imputation was applied because clustering algorithms require complete numeric matrices and removing countries would reduce global coverage.
- Imputation was performed only inside this modeling stage; upstream datasets were not modified.
- The imputation strategy is intentionally simple and reproducible. It preserves all countries but reduces variance for incomplete records, so countries with many missing values should be interpreted with caution.

### Highest Missingness by Feature

| feature_name | missing_count | missing_pct |
| --- | --- | --- |
| renewable_electricity_share_pct | 31 | 14.2857 |
| renewable_capacity_per_billion_gdp_mw | 25 | 11.5207 |
| total_energy_intensity_of_gdp_mj_per_usd | 24 | 11.0599 |
| ghg_per_gdp_t_co2eq_per_kusd | 22 | 10.1382 |
| ghg_per_capita_t_co2eq_per_capita | 21 | 9.6774 |
| hydropower_share_of_renewable_capacity_pct | 16 | 7.3733 |
| solar_share_of_renewable_capacity_pct | 15 | 6.9124 |
| wind_share_of_renewable_capacity_pct | 15 | 6.9124 |
| gdp_per_capita_constant_2015_usd | 15 | 6.9124 |
| bioenergy_geothermal_share_of_renewable_capacity_pct | 15 | 6.9124 |

## Scaling Evaluation

Median absolute skewness across features is 3.52. Median IQR outlier rate across features is 8.33%. Best StandardScaler silhouette is 0.254; best RobustScaler silhouette is 0.853. Best StandardScaler Davies-Bouldin is 1.154; best RobustScaler Davies-Bouldin is 0.098. Best-silhouette StandardScaler solution has minimum cluster size 53; best-silhouette RobustScaler solution has minimum cluster size 1. StandardScaler is preferred because RobustScaler produced singleton or near-singleton outlier clusters for every K, while StandardScaler retained an interpretable minimum cluster size for at least one candidate solution.

The scaling decision prioritizes interpretability and portfolio usability over maximizing a single internal metric. StandardScaler keeps all selected features on comparable units for Euclidean distance while preserving meaningful differences among high-intensity countries. RobustScaler was evaluated because several features are skewed, but its candidate solutions isolated outlier countries into clusters too small to support executive segmentation.

### Raw Distribution Diagnostics

| feature_name | missing_pct | skewness | iqr_outlier_pct |
| --- | --- | --- | --- |
| access_to_electricity_pct | 0.9217 | -1.9676 | 18.1395 |
| renewable_capacity_additions_2018_2023_mw_per_million_people | 6.9124 | 2.3915 | 12.8713 |
| net_energy_import_dependency_pct | 6.4516 | -3.5429 | 12.8079 |
| bioenergy_geothermal_share_of_renewable_capacity_pct | 6.9124 | 2.7898 | 12.3762 |
| gdp_per_capita_constant_2015_usd | 6.9124 | 3.5150 | 9.9010 |
| ghg_per_capita_t_co2eq_per_capita | 9.6774 | 3.5731 | 9.1837 |
| total_energy_intensity_of_gdp_mj_per_usd | 11.0599 | 2.4906 | 8.8083 |
| renewable_capacity_per_million_people_mw | 6.9124 | 4.5195 | 8.4158 |
| renewable_capacity_per_billion_gdp_mw | 11.5207 | 5.8146 | 8.3333 |
| renewable_generation_per_capita_kwh | 5.9908 | 8.4446 | 7.3529 |

### Scaler Comparison

| scaler | best_k_by_silhouette | best_silhouette | min_cluster_size_at_best_silhouette | best_viable_k | best_viable_silhouette | best_davies_bouldin | best_calinski_harabasz | median_abs_p95 | median_pct_abs_gt_3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| StandardScaler | 2 | 0.2544 | 53 | 3.0000 | 0.1712 | 1.1535 | 34.7647 | 1.7807 | 1.8433 |
| RobustScaler | 2 | 0.8531 | 1 |  |  | 0.0976 | 66.1417 | 3.1291 | 5.5300 |

Scaler comparison metrics are candidate-run diagnostics. The final selected K-Means solution is refit with a higher initialization count and reported in the Candidate K Evaluation table below.

Chosen scaler: `StandardScaler`.

## Candidate K Evaluation

K=2 is included as a statistical benchmark. It is not eligible as the final segmentation because the approved business question requires multiple transition profiles rather than a binary split.

| k | wcss | silhouette_score | davies_bouldin_index | calinski_harabasz_index | gap_statistic | min_cluster_size | max_cluster_size |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2.0000 | 3,193.1383 | 0.2544 | 2.0593 | 33.3873 | 1.7321 | 53.0000 | 164.0000 |
| 3.0000 | 2,807.4320 | 0.1693 | 1.7976 | 33.5993 | 1.7713 | 23.0000 | 103.0000 |
| 4.0000 | 2,519.4584 | 0.1829 | 1.5913 | 32.9585 | 1.8118 | 3.0000 | 91.0000 |
| 5.0000 | 2,245.9067 | 0.1804 | 1.4602 | 34.0548 | 1.8796 | 3.0000 | 84.0000 |
| 6.0000 | 2,049.2854 | 0.1888 | 1.3163 | 33.7659 | 1.9219 | 2.0000 | 82.0000 |
| 7.0000 | 1,868.5621 | 0.1907 | 1.1535 | 34.0986 | 1.9757 | 1.0000 | 80.0000 |
| 8.0000 | 1,704.4226 | 0.1770 | 1.1861 | 34.7647 | 2.0319 | 1.0000 | 75.0000 |

Recommended K: `3`.

K=3 is selected because it is the simplest eligible solution that preserves multiple interpretable country profiles without creating very small residual clusters. The selected solution does not maximize every internal metric independently; it is a documented tradeoff across separation, balance, reproducibility, and business interpretability. K=2 is statistically simpler with silhouette 0.254, DB 2.059, and CH 33.4, but it creates a binary segmentation that is too coarse for the approved business question. K=4 is more granular but has silhouette 0.183, DB 1.591, and minimum cluster size 3.

## Algorithms

- Hierarchical clustering: Ward linkage with Euclidean distance on the imputed and scaled feature matrix.
- K-Means: K-Means++ initialization, fixed random_state = 42, multiple initializations, and Euclidean distance on the same imputed and scaled feature matrix.

Hierarchical clustering is used as a structure check because it exposes whether countries merge gradually or form clear branches. K-Means is used for final assignments because its centroid-based output is easier to validate, explain and operationalize in BI. Euclidean distance is appropriate after scaling because the final input matrix contains continuous numeric indicators rather than text, classes or binary flags.

Alternative algorithms are not used for the final published assignments. They are compared in the separate technical audit so the production methodology remains simple while the review evidence remains explicit:

- Gaussian Mixture Models provide soft membership probabilities, but the audit rejected them for final use because covariance-based profiles were less transparent for BI storytelling.
- DBSCAN can detect density-based groups, but the audit rejected it because high-dimensional country data produced parameter-sensitive clusters and noise labels.
- Agglomerative Ward is retained as a structural check, but K-Means remains the final assignment method because centroid reporting is more direct.
- Spectral clustering produced a plausible sensitivity benchmark, but it was rejected for final use because the graph-affinity construction adds a parameter layer with weaker business explainability.
