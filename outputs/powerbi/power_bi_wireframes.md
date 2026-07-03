# Power BI Wireframes

Canvas: 1920 x 1080 px, 16:9.

## Page 1: Executive Overview

```text
┌────────────────────────────────────────────────────────────────────────────────────────────┐
│ Mapping the Global Energy Transition                  Country | Cluster | Region | Income │
│ Executive view of country transition profiles                                                │
├────────────────────────────────────────────────────────────────────────────────────────────┤
│ [Countries] [Clusters] [Avg Renewable Share] [Avg Emissions] [Avg GDP per Capita]          │
├─────────────────────────────────────────────────────────────┬───────────────┬──────────────┤
│                                                             │ Cluster       │ Top Countries │
│                                                             │ Distribution  │ by Renewable  │
│                                                             │               │ Share         │
│                    WORLD MAP BY CLUSTER                     ├───────────────┤              │
│                                                             │ Cluster Cards │              │
│                                                             │ C1 / C2 / C3  │              │
│                                                             │               │              │
└─────────────────────────────────────────────────────────────┴───────────────┴──────────────┘
```

## Page 2: Cluster Profiles

```text
┌────────────────────────────────────────────────────────────────────────────────────────────┐
│ Cluster Profiles                                         Cluster | Region | Income Group   │
├──────────────────────┬─────────────────────────────────────────────────────────────────────┤
│ Cluster Selector     │ Cluster Description + Representative Countries                       │
├──────────────────────┴────────────────────┬────────────────────────┬──────────────────────┤
│ Radar / Z-score Profile                    │ Technology Mix         │ Cluster Heatmap       │
│ Renewable | Emissions | Energy | Economy   │ Solar Wind Hydro Other │ Feature z-scores      │
├────────────────────────────────────────────┴────────────────────────┴──────────────────────┤
│ Top Countries by Selected Metric                  Bottom Countries by Selected Metric       │
└────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Page 3: Country Explorer

```text
┌────────────────────────────────────────────────────────────────────────────────────────────┐
│ Country Explorer                                      Country Selector | Context Filters    │
├──────────────────────────────┬─────────────────────────────────────────────────────────────┤
│ Country Identity Card        │ Country KPI Strip                                             │
│ Cluster assignment           │ Renewable share | GDP | Emissions | Electricity | Energy     │
├──────────────────────────────┼────────────────────────────┬────────────────────────────────┤
│ Country vs Cluster Average   │ Technology Mix              │ Peer Comparison                │
│ Dumbbell comparison          │ Renewable capacity shares   │ Same-cluster countries         │
├──────────────────────────────┴────────────────────────────┴────────────────────────────────┤
│ Same-Cluster Peer Countries                         Country Metric Ranking                 │
└────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Page 4: Transition Insights

```text
┌────────────────────────────────────────────────────────────────────────────────────────────┐
│ Transition Insights                                  Country | Cluster | Region | Income   │
├──────────────────────────────┬──────────────────────────────┬──────────────────────────────┤
│ Renewables vs Emissions      │ GDP vs Renewable Share        │ Energy Use vs Emissions       │
│ Scatter / bubble             │ Scatter / bubble              │ Scatter / bubble              │
├──────────────────────────────┼─────────────────────────────────────────────┬────────────────┤
│ Renewable Capacity vs        │ Cluster Feature Heatmap                      │ Insight Cards  │
│ Electricity Demand           │ Z-score comparison                           │ Notes/Caveats  │
└──────────────────────────────┴─────────────────────────────────────────────┴────────────────┘
```
