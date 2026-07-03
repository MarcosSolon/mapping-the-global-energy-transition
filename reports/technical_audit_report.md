# Technical Audit Report

Generated at: 2026-06-27T21:10:14+00:00

## Executive Technical Verdict

The analytical pipeline is reproducible from the validated processed master dataset through feature engineering, clustering outputs and website-facing CSVs. The final K=3 K-Means solution remains defensible as a portfolio segmentation, but it should be presented as a pragmatic business segmentation rather than a discovery of sharply separated natural classes.

Final published metrics after reproduction: silhouette 0.1693, Davies-Bouldin 1.7976, Calinski-Harabasz 33.5993, minimum cluster size 23, maximum cluster size 103.

## 1. Reproducibility Verification

The feature-engineering and clustering scripts were rerun end-to-end using the local workspace Python runtime. Outputs were regenerated without manual intervention. Arrow emitted CPU-info warnings because the sandbox blocks low-level hardware queries; these warnings do not affect dataset content or model results.

| artifact | exists | sha256 | rows | columns |
| --- | --- | --- | --- | --- |
| master_dataset_csv | True | 97e63908309a4f92fa242b31d56be8b6a080ce9aa1746a95c9f8cd24a741a342 | 2170.0000 | 33.0000 |
| master_dataset_parquet | True | 104da595bef0b2aa4754a466747fb7fc3c02ef44d060cd82f2e35a72de936b71 |  |  |
| clustering_dataset_csv | True | 7fe03ea7b5bfb3b3e036aa9f505f99326f464d010ba10ce34bc7ac2842e1f9cd | 217.0000 | 24.0000 |
| clustering_dataset_parquet | True | dc31d94cf3eb0b0d830a053fcd363e6de6dedd501de56a5a89240ca6c27b6313 |  |  |
| clustered_dataset_csv | True | 050b0e15b9fdd7b4d22532103e88954e4431eec364c009706ad607ff3e50974d | 217.0000 | 28.0000 |
| clustered_dataset_parquet | True | e0637cca2b35eb8d214346f07795896e0e0004aff815ce1e4bff569e2ae54d57 |  |  |
| cluster_metrics | True | c536315619fa303907627dd762387cbb990c93d7a4ba85c5525e46f1a9df99e7 | 7.0000 | 16.0000 |
| cluster_assignment | True | 16d977dab36a147d34e3e6c3f61792a885681e932244af4e01a733b43c03a5de | 217.0000 | 11.0000 |
| cluster_summary | True | 7f9a8284fe1b9f2d7698989007acb7d0bfe2badc4fc441998ddf1b1c464bb7a1 | 3.0000 | 10.0000 |
| cluster_profiles | True | 734b4492accc9aee439c017fc45688367017c9b9b06984b6f0ea6b11bb964c10 | 51.0000 | 9.0000 |
| website_clustered_dataset_matches_processed | True | content_match |  |  |
| website_cluster_metrics_matches_outputs | True | content_match |  |  |
| website_cluster_assignment_matches_outputs | True | content_match |  |  |
| website_cluster_summary_matches_outputs | True | content_match |  |  |
| website_cluster_profiles_matches_outputs | True | content_match |  |  |
| website_selected_features_matches_outputs | True | content_match |  |  |

All audited artifacts exist and all website-facing clustering tables match the generated analytical outputs by CSV content.

## 2. Feature Robustness

The audit evaluated multicollinearity, between-cluster contribution and leave-one-feature-out ablation. Standardization controls raw variance dominance in the distance calculation, so feature dominance was assessed using between-cluster sum-of-squares share on the scaled matrix.

### Highest VIF Values

| feature_name | r_squared_against_other_features | vif |
| --- | --- | --- |
| hydropower_share_of_renewable_capacity_pct | 0.9608 | 25.5075 |
| renewable_capacity_per_million_people_mw | 0.9583 | 23.9540 |
| renewable_generation_per_capita_kwh | 0.9523 | 20.9799 |
| solar_share_of_renewable_capacity_pct | 0.9522 | 20.9374 |
| electricity_consumption_per_capita_kwh | 0.8925 | 9.3014 |
| wind_share_of_renewable_capacity_pct | 0.8357 | 6.0865 |
| ghg_per_capita_t_co2eq_per_capita | 0.8323 | 5.9618 |
| renewable_capacity_additions_2018_2023_mw_per_million_people | 0.7986 | 4.9664 |
| ghg_per_gdp_t_co2eq_per_kusd | 0.7019 | 3.3543 |
| bioenergy_geothermal_share_of_renewable_capacity_pct | 0.6665 | 2.9981 |

Several selected features exceed VIF > 10. They were not removed automatically because the correlated pairs represent different business constructs, especially infrastructure stock versus delivered renewable output and electricity demand versus total energy demand.

### Strongest Between-Cluster Feature Contributions

| feature_name | between_cluster_ss_share | centroid_range_z | global_scaled_variance |
| --- | --- | --- | --- |
| hydropower_share_of_renewable_capacity_pct | 0.6392 | 1.6942 | 1.0000 |
| solar_share_of_renewable_capacity_pct | 0.5501 | 1.5412 | 1.0000 |
| renewable_capacity_per_million_people_mw | 0.5079 | 2.3277 | 1.0000 |
| renewable_capacity_additions_2018_2023_mw_per_million_people | 0.4579 | 2.3052 | 1.0000 |
| gdp_per_capita_constant_2015_usd | 0.4011 | 2.1756 | 1.0000 |
| renewable_electricity_share_pct | 0.3957 | 1.5201 | 1.0000 |
| electricity_consumption_per_capita_kwh | 0.2808 | 1.8035 | 1.0000 |
| renewable_generation_per_capita_kwh | 0.2803 | 1.7616 | 1.0000 |
| wind_share_of_renewable_capacity_pct | 0.1656 | 1.3443 | 1.0000 |
| access_to_electricity_pct | 0.1081 | 0.8963 | 1.0000 |
| ghg_per_capita_t_co2eq_per_capita | 0.0807 | 0.7222 | 1.0000 |
| renewable_capacity_per_billion_gdp_mw | 0.0714 | 0.7124 | 1.0000 |

### Leave-One-Feature-Out Ablation

| dropped_feature | silhouette_delta_vs_baseline | davies_bouldin_delta_vs_baseline | ari_vs_baseline | min_cluster_size | audit_decision |
| --- | --- | --- | --- | --- | --- |
| hydropower_share_of_renewable_capacity_pct | 0.1569 | -0.2408 | 0.2249 | 18 | Retain |
| solar_share_of_renewable_capacity_pct | 0.0419 | -0.0893 | 0.2300 | 3 | Retain |
| access_to_electricity_pct | 0.0167 | -0.0626 | 0.8222 | 26 | Retain |
| bioenergy_geothermal_share_of_renewable_capacity_pct | 0.0124 | -0.0922 | 0.9830 | 23 | Retain |
| total_energy_intensity_of_gdp_mj_per_usd | 0.0120 | -0.0800 | 0.9890 | 24 | Retain |
| wind_share_of_renewable_capacity_pct | 0.0107 | -0.0998 | 0.8417 | 12 | Retain |

No selected feature was removed during the audit. Some removals improve one internal metric, but they either materially alter assignments, reduce the interpretive dimensionality of the transition profiles, or create less useful profile balance. This is documented as a conscious interpretability-versus-metric tradeoff rather than an automatic optimization.

## 3. Challenge to the Choice of K

K=2 was added to the audit as a direct challenge. It has a higher silhouette than K=3 under StandardScaler, which is expected because a coarse binary split can improve average separation. It was rejected as the final model because it collapses the approved business question into two groups and removes the more useful distinction between hydro-oriented systems and solar-heavy lower-renewable-share systems.

| k | silhouette_score | davies_bouldin_index | calinski_harabasz_index | min_cluster_size | max_cluster_size | audit_interpretation |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 0.2544 | 2.0593 | 33.3873 | 53 | 164 | Rejected as binary/coarse segmentation |
| 3 | 0.1693 | 1.7976 | 33.5993 | 23 | 103 | Final selected compromise |
| 4 | 0.1829 | 1.5913 | 32.9585 | 3 | 91 | Rejected because it creates very small residual clusters |
| 5 | 0.1804 | 1.4602 | 34.0548 | 3 | 84 | Rejected because it creates very small residual clusters |
| 6 | 0.1888 | 1.3163 | 33.7659 | 2 | 82 | Rejected because it creates very small residual clusters |
| 7 | 0.1907 | 1.1535 | 34.0986 | 1 | 80 | Rejected because it creates very small residual clusters |
| 8 | 0.1770 | 1.1861 | 34.7647 | 1 | 75 | Rejected because it creates very small residual clusters |

K=4 through K=8 improve some compactness/separation metrics but repeatedly create clusters below the minimum interpretability threshold. K=3 remains the best compromise because it is the smallest eligible non-binary segmentation with no tiny residual cluster.

## 4. Sensitivity Analysis

### Random Seed Stability

| metric | mean | std | min | 50% | max |
| --- | --- | --- | --- | --- | --- |
| ari_vs_baseline | 0.9729 | 0.0232 | 0.8807 | 0.9673 | 1.0000 |
| silhouette_score | 0.1704 | 0.0009 | 0.1681 | 0.1711 | 0.1725 |
| min_cluster_size | 24.4400 | 1.8861 | 21.0000 | 26.0000 | 28.0000 |
| max_cluster_size | 101.9000 | 1.6568 | 100.0000 | 101.5000 | 105.0000 |

The random-seed test shows high assignment stability: ARI remains high across 50 seeds. The final model is not materially dependent on a single lucky initialization.

### Scaling Sensitivity

| scaler | ari_vs_standard_baseline | silhouette_score | davies_bouldin_index | min_cluster_size | max_cluster_size |
| --- | --- | --- | --- | --- | --- |
| StandardScaler | 1.0000 | 0.1693 | 1.7976 | 23 | 103 |
| RobustScaler | 0.0275 | 0.7554 | 0.6481 | 1 | 213 |
| NoScaler | 0.1703 | 0.7362 | 0.3814 | 1 | 176 |

RobustScaler produces mathematically attractive scores by isolating outlier-like countries, but it creates singleton or near-singleton clusters in broader K testing. NoScaler is rejected because unscaled units allow high-magnitude variables to dominate Euclidean distance.

### Minor Feature Perturbation

| metric | mean | std | min | 50% | max |
| --- | --- | --- | --- | --- | --- |
| ari_vs_baseline | 0.9580 | 0.0280 | 0.8705 | 0.9637 | 1.0000 |
| silhouette_score | 0.1692 | 0.0015 | 0.1634 | 0.1692 | 0.1718 |
| min_cluster_size | 24.2250 | 2.1778 | 21.0000 | 23.5000 | 29.0000 |
| max_cluster_size | 103.0750 | 2.2348 | 98.0000 | 103.0000 | 108.0000 |

Feature perturbation used Gaussian noise with sigma=0.05 in scaled units. Assignment stability remains acceptable for a portfolio segmentation, with boundary movement expected around overlapping clusters.

## 5. Alternative Algorithms

| algorithm | configuration | ari_vs_final_kmeans | silhouette_score | davies_bouldin_index | min_cluster_size | max_cluster_size | noise_count | rejection_or_acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K-Means | K=3, StandardScaler, Euclidean distance | 1.0000 | 0.1693 | 1.7976 | 23.0000 | 103.0000 | 0 | Accepted as final model |
| Agglomerative Ward | Ward linkage, Euclidean distance, K=3 | 0.5718 | 0.1631 | 1.6438 | 2.0000 | 108.0000 | 0 | Retained as structural check; not used for final assignments because centroid reporting is less direct. |
| Gaussian Mixture | Full covariance, K=3, hard assignment from posterior maximum | 0.1352 | 0.1071 | 2.3975 | 26.0000 | 115.0000 | 0 | Rejected for final use because soft covariance-based profiles are harder to communicate and produce less transparent BI centroids. |
| Spectral Clustering | RBF affinity with median distance heuristic, K=3 | 0.8008 | 0.1693 | 1.8141 | 41.0000 | 89.0000 | 0 | Rejected for final use because the graph construction adds a parameter layer with weaker business explainability. |
| DBSCAN | eps=5.353, min_samples=8, kth-distance percentile=95 |  |  |  |  |  | 6 | Rejected for final use because density parameters create noise labels or unstable cluster counts in high-dimensional country data. |

Agglomerative Ward is useful as a structural validation check and remains close enough to support the current segmentation logic. Gaussian Mixture and Spectral Clustering add modeling flexibility but reduce interpretability for the executive dashboard. DBSCAN is not appropriate as the final model because density assumptions in 17-dimensional country data produce parameter-sensitive clusters and/or noise labels.

## 6. Outlier Assessment

| iso3 | country_name | cluster_id | iqr_outlier_feature_count | max_abs_scaled_value | distance_to_assigned_centroid |
| --- | --- | --- | --- | --- | --- |
| ISL | Iceland | 1 | 7 | 11.7221 | 14.4182 |
| BTN | Bhutan | 1 | 6 | 9.8146 | 10.6604 |
| NOR | Norway | 1 | 6 | 7.3497 | 8.8843 |
| QAT | Qatar | 3 | 6 | 5.9622 | 7.6842 |
| FIN | Finland | 1 | 6 | 4.7022 | 3.6382 |
| DNK | Denmark | 1 | 6 | 2.6255 | 2.8269 |
| MNG | Mongolia | 3 | 5 | 3.2848 | 6.0666 |
| TKM | Turkmenistan | 2 | 5 | 4.4958 | 5.6355 |
| KWT | Kuwait | 3 | 5 | 3.9545 | 5.3664 |
| ARE | United Arab Emirates | 3 | 5 | 2.3606 | 4.1022 |
| AUS | Australia | 1 | 5 | 3.3821 | 3.2486 |
| SAU | Saudi Arabia | 3 | 5 | 2.0501 | 3.1336 |

| test | ari_vs_baseline | silhouette_score | davies_bouldin_index | min_cluster_size | max_cluster_size |
| --- | --- | --- | --- | --- | --- |
| Baseline | 1.0000 | 0.1693 | 1.7976 | 23 | 103 |
| Winsorized scaled features | 0.8686 | 0.1997 | 1.6277 | 32 | 97 |
| Top 5 outlier countries removed for stress test | 0.8303 | 0.1859 | 1.7904 | 34 | 90 |

Extreme observations influence some validation metrics, but the audit-only winsorization and top-outlier removal stress tests do not justify removing countries from the published analysis. Keeping all countries is consistent with the global coverage objective, provided the limitations remain visible.

## 7. Internal Consistency

The clustering pipeline now writes website-facing CSVs directly from the same generated DataFrames used for analytical outputs. This removes the previous risk that website assets could remain stale after a rerun.

## 8. Scientific Defensibility

- K=3 is defensible as a business segmentation, not as the statistically strongest natural partition.
- StandardScaler is defensible because it prevents raw unit dominance and avoids RobustScaler's singleton-cluster behavior.
- Median imputation is defensible for country coverage, but incomplete countries require caution because imputation reduces variance.
- K-Means is defensible because the project needs transparent centroids and BI-ready assignments; it is not claimed to be the only valid clustering approach.
- Cluster labels are defensible only as descriptive shorthand for observed feature profiles.

## Files Generated by This Audit

- `outputs/technical_audit/k_challenge.csv`
- `outputs/technical_audit/feature_vif.csv`
- `outputs/technical_audit/feature_importance.csv`
- `outputs/technical_audit/feature_ablation.csv`
- `outputs/technical_audit/random_seed_sensitivity.csv`
- `outputs/technical_audit/scaling_sensitivity.csv`
- `outputs/technical_audit/perturbation_sensitivity.csv`
- `outputs/technical_audit/alternative_algorithms.csv`
- `outputs/technical_audit/outlier_influence.csv`
- `outputs/technical_audit/influential_observations.csv`
- `outputs/technical_audit/reproducibility_manifest.csv`

## Recommendations Intentionally Left Outside Current Scope

- Add a bootstrap stability study over resampled countries before presenting the clusters as a formal typology.
- Evaluate K-Medoids if future work prioritizes robustness to extreme observations over centroid interpretability.
- Add policy, grid reliability and storage indicators if official, globally comparable data become available.
- Reassess the model after each annual data refresh because country transition profiles may move as renewable portfolios mature.
