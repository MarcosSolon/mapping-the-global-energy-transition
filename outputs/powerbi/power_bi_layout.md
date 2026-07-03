# Power BI Layout Specification

Recommended canvas: 16:9 widescreen, 1920 x 1080 px.  
Report density: executive consulting dashboard, not a dense operational report.  
Default page background: `#FFFFFF`.  
Section background: `#F3F5F7`.  
Card background: `#FFFFFF`, border `#D9DEE5`, radius 6 px.

## Global Layout Rules

Use a consistent page shell:

- Top header: 88 px
- Left page title area: 520 px wide
- Right filter strip: 1,200 px wide
- Main content area: starts at y = 110 px
- Footer methodology note: y = 1030 px

Typography style:

- Page title: large, strong, deep blue
- Section heading: medium, deep blue
- Visual title: compact, semibold
- Axis labels: medium gray
- Data labels: use only where they add clarity

Do not use decorative backgrounds, image cards, unnecessary shadows, or saturated color blocks.

## Page 1: Executive Overview

Objective: Provide immediate understanding of global cluster positioning.

### Layout

| Zone | Position | Visual |
| --- | --- | --- |
| Header | x 40, y 24, w 720, h 56 | Page title and subtitle |
| Filter strip | x 820, y 24, w 1,060, h 56 | Country, Cluster, Region, Income Group slicers |
| KPI row | x 40, y 120, w 1,840, h 130 | Five KPI cards |
| Map | x 40, y 280, w 1,090, h 560 | World map colored by cluster |
| Cluster distribution | x 1,160, y 280, w 340, h 250 | Horizontal bar chart |
| Renewable share ranking | x 1,530, y 280, w 350, h 560 | Top countries by renewable share |
| Cluster cards | x 1,160, y 560, w 340, h 280 | Three compact cluster cards |
| Footer note | x 40, y 1,030, w 1,840, h 30 | Methodology/caveat note |

### Visual Details

KPI cards:

- Countries analyzed: `[Countries Analyzed]`
- Number of clusters: `[Cluster Count]`
- Average renewable share: `[Average Renewable Share]`
- Average emissions per capita: `[Average Emissions per Capita]`
- Average GDP per capita: `[Average GDP per Capita]`

World map:

- Location: `DimCountry[country_name]`
- Legend: `DimCluster[cluster_name]`
- Tooltip: country, region, income group, cluster, renewable share, emissions, GDP per capita, silhouette score

Cluster distribution:

- Axis: `DimCluster[cluster_name]`
- Value: `[Countries in Cluster]`
- Sort: descending by country count

Countries by renewable share:

- Axis: `DimCountry[country_name]`
- Value: `[Average Renewable Share]`
- Filter: Top N = 15 by `[Average Renewable Share]`
- Tooltip: cluster, region, emissions per capita, GDP per capita

Cluster summary cards:

- Source: `DimCluster`
- Content: cluster name, country count, share of countries, top positive signals, sample countries

## Page 2: Cluster Profiles

Objective: Explain the statistical profile and business interpretation of each cluster.

### Layout

| Zone | Position | Visual |
| --- | --- | --- |
| Header | x 40, y 24, w 720, h 56 | Page title and subtitle |
| Filter strip | x 820, y 24, w 1,060, h 56 | Cluster, Region, Income Group slicers |
| Cluster selector | x 40, y 120, w 450, h 70 | Cluster button slicer |
| Cluster description card | x 520, y 120, w 1,360, h 120 | Cluster narrative and representative countries |
| Radar chart | x 40, y 230, w 560, h 410 | Selected cluster multidimensional profile |
| Technology mix | x 630, y 230, w 590, h 410 | 100% stacked bar or grouped bars |
| Z-score heatmap | x 1,250, y 230, w 630, h 410 | Cluster x feature z-score heatmap |
| Top countries | x 40, y 690, w 890, h 300 | Top countries by selected metric |
| Bottom countries | x 990, y 690, w 890, h 300 | Bottom countries by selected metric |
| Footer note | x 40, y 1,030, w 1,840, h 30 | Caveat about silhouette and overlap |

### Radar Chart

Use a certified radar chart visual if allowed. When custom visuals are not permitted, use a horizontal z-score bar chart based on `FactClusterProfile`.

Radar dimensions:

- Renewable capacity intensity
- Renewable electricity share
- Technology mix concentration
- Electricity demand intensity
- Energy efficiency
- Energy security
- Emissions intensity
- Economic capacity

Radar values should be based on z-score or indexed values from `FactClusterProfile[z_score_relative_to_global_mean]`.

### Technology Mix

Use selected cluster averages:

- Solar share of renewable capacity
- Wind share of renewable capacity
- Hydropower share of renewable capacity
- Bioenergy + geothermal share of renewable capacity

Preferred visual: 100% stacked horizontal bar by cluster.

## Page 3: Country Explorer

Objective: Allow a country-level drilldown without changing the clustering assignment.

### Layout

| Zone | Position | Visual |
| --- | --- | --- |
| Header | x 40, y 24, w 720, h 56 | Page title and subtitle |
| Country selector | x 820, y 24, w 360, h 56 | Single-select country slicer |
| Context filters | x 1,210, y 24, w 670, h 56 | Cluster, Region, Income Group |
| Country identity card | x 40, y 120, w 500, h 170 | Country, region, income group, cluster |
| KPI strip | x 570, y 120, w 1,310, h 170 | Six country metrics |
| Country vs cluster | x 40, y 330, w 650, h 360 | Bar or dumbbell comparison |
| Technology mix | x 720, y 330, w 500, h 360 | Renewable capacity mix |
| Peer comparison scatter | x 1,250, y 330, w 630, h 360 | Same-cluster countries compared on selected metrics |
| Peer table | x 40, y 730, w 900, h 260 | Same-cluster nearest peer countries |
| Metric ranking | x 980, y 730, w 900, h 260 | Country rank table across selected metrics |

### Peer Countries

Use countries in the same cluster. Sort by the selected metric or by absolute difference from the selected country's value.

Important label: "Nearest peers in the selected transition profile". This is a comparison aid, not an official ranking.

## Page 4: Transition Insights

Objective: Explain relationships behind the cluster structure.

### Layout

| Zone | Position | Visual |
| --- | --- | --- |
| Header | x 40, y 24, w 720, h 56 | Page title and subtitle |
| Filter strip | x 820, y 24, w 1,060, h 56 | Country, Cluster, Region, Income Group |
| Scatter 1 | x 40, y 120, w 580, h 390 | Renewable share vs emissions |
| Scatter 2 | x 670, y 120, w 580, h 390 | GDP per capita vs renewable share |
| Scatter 3 | x 1,300, y 120, w 580, h 390 | Energy consumption vs emissions |
| Scatter 4 | x 40, y 560, w 580, h 390 | Renewable capacity vs electricity demand |
| Heatmap | x 670, y 560, w 760, h 390 | Cluster z-score heatmap |
| Annotation panel | x 1,470, y 560, w 410, h 390 | Notable insights and caveats |

### Annotation Panel

Use static insight cards:

- Advanced Renewable Capacity Leaders combine high renewable capacity intensity with high income and lower energy intensity of GDP.
- Hydro-Renewable Electricity Systems have higher renewable electricity share but lower income and electricity consumption per capita.
- Solar-Leaning Low-Renewable-Share Systems have high solar capacity share but lower renewable electricity share, suggesting solar deployment has not yet translated into dominant renewable generation.
