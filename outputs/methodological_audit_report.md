# Methodological Audit Report

Generated at: 2026-06-27

## Executive Summary

This audit reviewed the project as a professional data science case study rather than as a dashboard demonstration. The review focused on methodology, feature engineering, clustering assumptions, validation interpretation, cluster narratives, limitations, reproducibility and terminology consistency.

The project remains publishable as an unsupervised segmentation case study, with one important framing condition: the K=3 clusters should be presented as broad energy-transition profiles, not as naturally separated country classes. The final validation metrics show limited-to-moderate separation, which is expected in global country-level energy data where transition pathways sit on continua.

No clustering features were removed. A one-feature ablation review found that removing some technology-mix features improves one internal metric, but does so by weakening the business objective, reducing profile explainability or creating poorly balanced clusters. The final feature set is retained because it balances statistical adequacy, interpretability and executive usability.

## Methodological Improvements Made

### Scope and Terminology

- Standardized terminology around `features`, `indicators`, `countries and economies`, `clusters`, and `profiles`.
- Clarified that cluster labels are descriptive portfolio names derived from observed feature distributions.
- Added explicit language stating that clusters are not official classifications, rankings, forecasts, policy recommendations or causal explanations.
- Replaced broad claims about model quality with language tied to measurable evidence.

### Feature Engineering

- Added a methodological rationale explaining why raw country-size totals are excluded from clustering.
- Clarified that selected features are organized around transition readiness, economic context, renewable infrastructure intensity, technology mix, energy demand/security and emissions intensity.
- Documented why features remain in natural units during feature engineering and are standardized only during modeling.
- Clarified that percentage-share features are retained in 0-100 form until modeling because scaling is handled later.
- Added a post-audit feature review section to the feature selection report.

### Feature Redundancy Review

The selected feature set contains one pair above the high-correlation threshold:

| feature_1 | feature_2 | Pearson correlation |
| --- | --- | --- |
| renewable_capacity_per_million_people_mw | renewable_generation_per_capita_kwh | 0.9013 |

This pair was retained because the two features measure different analytical concepts:

- `renewable_capacity_per_million_people_mw` measures installed renewable infrastructure stock.
- `renewable_generation_per_capita_kwh` measures delivered renewable electricity output.

The ablation test showed only marginal silhouette changes when either feature was removed. There is no strong evidence that removing one improves the model enough to justify losing the distinction between installed capacity and delivered generation.

### Feature Ablation Review

A one-feature-at-a-time ablation was performed using the K=3, median-imputed, StandardScaler-based setup. Results were saved to:

`outputs/methodological_audit_feature_ablation.csv`

Key outcomes:

- Full feature set final silhouette: 0.1693.
- Removing `hydropower_share_of_renewable_capacity_pct` increased silhouette to 0.3262 but created a dominant 170-country cluster and removed the defining feature of the hydro-renewable profile.
- Removing `solar_share_of_renewable_capacity_pct` increased silhouette to 0.2525 but produced a two-country minimum cluster and removed the defining feature of the solar-leaning profile.
- Removing `renewable_capacity_per_million_people_mw` or `renewable_generation_per_capita_kwh` changed silhouette by less than 0.003.

Decision: no selected feature was removed. Internal metrics alone were not allowed to override profile interpretability and cluster usability.

## Clustering Methodology Improvements

### Missing Values

The documentation now states that median imputation is a reproducible modeling-stage choice used to preserve global country coverage. It also documents the tradeoff: median imputation reduces variance for incomplete records and can pull incomplete countries toward the global median profile.

### Scaling

The scaling decision was expanded. StandardScaler was retained because the final model uses Euclidean distance across continuous indicators measured in different units. RobustScaler was evaluated and produced stronger headline metrics in candidate runs, but it isolated outlier countries into singleton or near-singleton clusters. Those outputs were rejected as unsuitable for executive segmentation.

### Algorithm Selection

The methodology now explains why:

- Hierarchical clustering is used as a structure check.
- K-Means is used for final assignments because centroid-based profiles are explainable and BI-friendly.
- Euclidean distance is acceptable after scaling because the feature matrix is continuous and numeric.

The methodology also documents why alternative algorithms were not implemented:

- Gaussian Mixture Models add soft membership but are harder to justify with skewed, imputed features.
- DBSCAN/HDBSCAN require density assumptions that are difficult in high-dimensional country data.
- K-Medoids could be robust to outliers, but K-Means remains more straightforward for centroid profiling.
- Spectral clustering adds complexity without solving the core issue of continuous transition pathways.

## Cluster Validation Improvements

The validation report now explains each metric:

- Silhouette Score: measures how close countries are to their assigned cluster compared with the nearest alternative cluster.
- Davies-Bouldin Index: compares within-cluster dispersion with between-cluster separation; lower is better.
- Calinski-Harabasz Index: compares between-cluster dispersion with within-cluster dispersion; higher is better.

Final model metrics were synchronized to the published assignment table:

| metric | final value | interpretation |
| --- | ---: | --- |
| Silhouette | 0.1693 | Limited separation; acceptable only for broad profile segmentation. |
| Davies-Bouldin | 1.7976 | Moderate overlap remains. |
| Calinski-Harabasz | 33.5993 | Directionally useful but not decisive by itself. |
| Cluster sizes | 23 / 91 / 103 | Balanced enough for storytelling and BI filtering. |

The documentation now states that no validation metric is interpreted in isolation. The selected K=3 solution is a tradeoff among statistical quality, cluster balance, reproducibility and interpretability.

## Cluster Interpretation Improvements

Cluster descriptions were reviewed to remove unsupported implications. The revised interpretation emphasizes observed feature distributions:

- Cluster 1 is described as a high renewable-capacity-intensity profile with above-average recent additions, GDP per capita and renewable generation per person. Because its mean silhouette is low, it is explicitly described as a profile with boundary overlap.
- Cluster 2 is described as a hydropower-heavy profile with above-average renewable electricity share, not as a universal transition leader.
- Cluster 3 is described as solar-leaning on average, with lower renewable electricity share and lower renewable intensity. The report avoids claiming that every country in the cluster follows the same solar pathway.

The reports now state that labels are shorthand for average statistical patterns, not causal claims or performance grades.

## Limitations Added or Strengthened

The limitations section was expanded across the website and reports to include:

- Dataset coverage differs by source and indicator.
- The project uses a 2023 analytical anchor year rather than a full dynamic transition trajectory.
- Some important transition dimensions are not included, such as policy quality, grid reliability, storage deployment, transmission capacity, electricity prices, fossil fuel subsidies and sector-level industrial structure.
- Missing values are imputed only during clustering and can reduce observed variance.
- K-Means assumes compact groups in scaled Euclidean space.
- Cluster assignments can be sensitive to preprocessing, imputation and feature inclusion.
- The analysis cannot infer causality.
- External validity is limited to country/economy-level comparison and should not be transferred to companies, projects or subnational regions without new data.

## Reproducibility Improvements

- The final metrics in `cluster_metrics.csv` were aligned with the published `cluster_assignment.csv`.
- The clustering pipeline was updated so future reruns update the selected-K row with final assignment metrics.
- The report generator was updated to preserve methodological explanations around imputation, scaling, algorithm selection and validation interpretation.
- The website continues to read static finalized outputs from `website/assets/data/`.
- Navigation anchors were validated: 15 internal links, 0 missing targets.
- Syntax checks passed for the modified JavaScript and Python files.

## Analytical Weaknesses Corrected

- Removed ambiguity between candidate K metrics and final assignment metrics.
- Added explicit caveats for low silhouette and overlapping clusters.
- Clarified that higher validation scores from alternative preprocessing were rejected because they produced clusters too small for the business use case.
- Documented the high-correlation feature pair and why it remains in the model.
- Replaced vague interpretation with measured feature-distribution language.
- Removed empty draft sections and outdated references from the website in the prior cleanup.

## Files Modified

- `website/index.html`
- `website/scripts/main.js`
- `reports/feature_engineering_report.md`
- `reports/feature_selection_report.md`
- `reports/clustering_methodology.md`
- `reports/cluster_validation_report.md`
- `reports/cluster_interpretation_report.md`
- `outputs/features/feature_engineering_report.md`
- `outputs/features/feature_selection_report.md`
- `outputs/clustering/clustering_methodology.md`
- `outputs/clustering/cluster_validation_report.md`
- `outputs/clustering/cluster_interpretation_report.md`
- `outputs/clustering/cluster_metrics.csv`
- `website/assets/data/cluster_metrics.csv`
- `src/features/clustering_dataset.py`
- `src/modeling/clustering_pipeline.py`

## New Files Created

- `outputs/methodological_audit_feature_ablation.csv`
- `reports/methodological_audit_report.md`
- `outputs/methodological_audit_report.md`

## Recommendations Left Outside Current Scope

These recommendations are intentionally not implemented in this audit because they would require a new modeling milestone:

- Run a full stability analysis using bootstrap resampling or repeated perturbations of the feature matrix.
- Evaluate K-Medoids if future work prioritizes medoid-based robustness over centroid interpretability.
- Test transformations for heavily skewed positive variables, with a documented decision rule for zeros and negative import-dependency values.
- Add uncertainty flags for countries with high missingness before imputation.
- Build a longitudinal clustering version using multiple years rather than a single 2023 anchor year.
- Add policy, grid, storage and electricity-market variables if official and globally comparable data become available.
