# Dashboard Navigation Specification

## Navigation Structure

Use a four-tab navigation bar at the top or left side of every page:

1. Executive Overview
2. Cluster Profiles
3. Country Explorer
4. Transition Insights

The active page should use deep blue text and a 3 px underline. Inactive pages should use medium gray.

## Global Filters

Sync these slicers across pages:

- Cluster
- Region
- Income Group

Country slicer behavior:

- Page 1: optional multi-select
- Page 2: not required unless used for top/bottom country visuals
- Page 3: required single-select
- Page 4: optional multi-select

## Drill Paths

### From Page 1 to Page 2

Clicking a cluster distribution bar or cluster card filters Page 2 to the selected cluster.

### From Page 1 to Page 3

Clicking a country on the map drills through to Country Explorer.

Drill-through field:

- `DimCountry[country_name]`

### From Page 2 to Page 3

Clicking a country in top/bottom charts drills through to Country Explorer.

### From Page 4 to Page 3

Clicking a scatter point drills through to Country Explorer.

## Bookmarks

Recommended bookmarks:

- `Overview_Default`
- `ClusterProfiles_AllClusters`
- `ClusterProfiles_SelectedCluster`
- `CountryExplorer_Default`
- `TransitionInsights_Default`
- `Methodology_Panel_Open`
- `Methodology_Panel_Closed`

## Tooltip Pages

Create two report tooltip pages:

### Country Tooltip

Fields:

- Country
- Cluster
- Region
- Income group
- Renewable electricity share
- GHG emissions per capita
- GDP per capita
- Renewable capacity per million people
- Silhouette score

### Cluster Tooltip

Fields:

- Cluster name
- Country count
- Share of countries
- Mean silhouette
- Top positive signals
- Top negative signals
- Representative countries

## Interaction Rules

World map:

- Selecting a cluster filters all cluster-specific visuals.
- Selecting a country should cross-highlight rankings and KPI cards.

Scatter plots:

- Cluster legend filters all visuals on Page 4.
- Country click opens Country Tooltip.

Cluster profile heatmap:

- Use highlighting rather than filtering when possible. The heatmap should remain comparative.

Country Explorer:

- Country slicer drives every visual.
- Peer country table should filter to same cluster and exclude selected country.

## Reset Controls

Each page should include a small reset icon in the filter strip:

- Tooltip: "Reset filters"
- Action: bookmark to page default

## Accessibility

- All visuals require descriptive titles.
- Avoid relying on color alone; include cluster labels.
- Ensure cluster colors pass contrast against white background.
- Use tooltips to explain technical metrics such as silhouette score, Davies-Bouldin index and Calinski-Harabasz index.
