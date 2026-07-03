# Power BI Specification

Project: Mapping the Global Energy Transition  
Phase: Business Intelligence specification only  
Primary data source: `clustered_dataset.parquet`  
Supporting tables: `cluster_summary.csv`, `cluster_profiles.csv`, `cluster_centroids.csv`, `cluster_metrics.csv`, `cluster_assignment.csv`

## 1. Objective

Design an executive Power BI report that explains how countries are positioned in the global energy transition using the validated clustering results.

The report must answer five business questions:

1. How are countries positioned in the global energy transition?
2. Which countries belong to each transition profile?
3. What differentiates one cluster from another?
4. Which renewable technologies dominate each profile?
5. How do emissions, electricity systems, economic development, and renewable maturity relate?

This specification does not build a PBIX file. It defines the semantic model, page structure, visuals, DAX measures, navigation, and implementation rules so another analyst can reproduce the dashboard exactly.

## 2. Non-Negotiable Scope Controls

Do not rebuild upstream datasets.  
Do not rerun ETL.  
Do not rerun feature engineering.  
Do not retrain clustering.  
Do not change `cluster_id`, `cluster_name`, or country assignments.  
Do not create new analytical clusters inside Power BI.

Power BI may create report-level measures, formatting tables, helper dimensions, and calculated display logic. These must support visualization only and must not alter the validated clustering output.

## 3. Approved Data Inputs

Load these files into Power BI:

| File | Recommended Table Name | Purpose |
| --- | --- | --- |
| `clustered_dataset.parquet` | `FactCountryTransition` | Primary country-level analytical table with cluster assignments and all selected features |
| `cluster_summary.csv` | `DimCluster` | Cluster-level descriptions, size, representative countries, and summary signals |
| `cluster_profiles.csv` | `FactClusterProfile` | Long-format cluster-feature statistics and z-scores |
| `cluster_centroids.csv` | `FactClusterCentroid` | Cluster centroid values in original units |
| `cluster_metrics.csv` | `FactClusterMetrics` | K-selection diagnostics |
| `cluster_assignment.csv` | `BridgeCountryCluster` | Lightweight country-to-cluster assignment table for interactions |

If Parquet import is unavailable, use `clustered_dataset.csv` with the same schema.

## 4. Dashboard Pages

The report has four pages:

1. Executive Overview
2. Cluster Profiles
3. Country Explorer
4. Transition Insights

Each page should use the same filter bar:

- Country
- Cluster
- Region
- Income group

Filters should be synced across pages, except Country Explorer where Country defaults to a single-select control.

## 5. Design Principles

Use a consulting-report aesthetic:

- Minimal color
- High information density
- Clear hierarchy
- Executive-readable labels
- No decorative images
- No unnecessary animation
- No 3D charts
- No gauge visuals unless used sparingly for one metric

Recommended palette:

| Token | Use | Color |
| --- | --- | --- |
| Deep blue | Primary text, selected cluster, titles | `#16324F` |
| Energy green | Positive renewable signal | `#2E7D32` |
| Pale green | Soft renewable background | `#E8F3EA` |
| Light gray | Section background and dividers | `#F3F5F7` |
| Medium gray | Axis, labels, secondary text | `#6B7280` |
| White | Canvas and cards | `#FFFFFF` |
| Caution amber | Caveats, low confidence notes | `#B7791F` |

Cluster colors:

| Cluster | Label | Color |
| --- | --- | --- |
| 1 | Advanced Renewable Capacity Leaders | Deep blue `#16324F` |
| 2 | Hydro-Renewable Electricity Systems | Green `#2E7D32` |
| 3 | Solar-Leaning Low-Renewable-Share Systems | Light teal `#4C9A8A` |

## 6. Required Executive KPIs

Page 1 must include:

- Countries analyzed
- Number of clusters
- Average renewable electricity share
- Average GHG emissions per capita
- Average GDP per capita

KPI cards should show:

- Metric value
- Unit
- Current filter context
- Optional small subtitle such as "2023 anchor year"

## 7. Required Visuals by Page

### Page 1: Executive Overview

Required visuals:

- World map colored by cluster
- Cluster distribution bar chart
- Top countries by renewable electricity share
- Cluster summary cards
- KPI row

Purpose:

Give a recruiter, hiring manager, or executive an immediate understanding of the final segmentation.

### Page 2: Cluster Profiles

Required visuals:

- Radar chart for selected cluster profile
- Technology mix comparison
- Cluster feature z-score heatmap
- Top countries and bottom countries by selected metric
- Summary cards for cluster description, key characteristics, and representative countries

Purpose:

Explain what makes each transition profile statistically and strategically distinct.

### Page 3: Country Explorer

Required visuals:

- Country selector
- Country KPI strip
- Cluster assignment card
- Technology mix bar
- Country vs cluster average comparison
- Peer countries inside the same cluster
- Same-cluster peer comparison using interpretable energy-transition metrics

Purpose:

Allow a viewer to inspect one country and understand its position relative to peer countries.

### Page 4: Transition Insights

Required visuals:

- Renewable share vs emissions scatter
- GDP per capita vs renewable share scatter
- Energy consumption per capita vs emissions scatter
- Renewable capacity per million people vs electricity consumption per capita scatter
- Cluster profile heatmap
- Annotation cards for notable patterns

Purpose:

Reveal cross-country relationships that explain why the clusters are meaningful.

## 8. Analytical Caveats to Display

The dashboard should include an unobtrusive methodology note:

- Clusters are broad transition profiles, not official classifications.
- Missing values were imputed during the clustering stage only.
- Some clusters overlap because national transition pathways exist on continua.
- Energy import dependency is a proxy based on energy production and consumption.

Place the caveat in a collapsible tooltip panel, an information icon, or a small methodology popover.

## 9. Final Cluster Narrative

Use the validated cluster names:

1. Advanced Renewable Capacity Leaders  
   Countries with high renewable capacity per capita, high renewable additions, high GDP per capita, and strong renewable generation per capita.

2. Hydro-Renewable Electricity Systems  
   Countries where hydropower dominates renewable capacity and renewable electricity share is comparatively high.

3. Solar-Leaning Low-Renewable-Share Systems  
   Countries where solar has a high share of renewable capacity but total renewable electricity share and renewable intensity remain comparatively lower.

## 10. Power BI Readiness

The clustered dataset is ready for BI implementation. The Power BI report should focus on interpretability, country exploration, and executive storytelling rather than additional modeling.
