# Recommended DAX Measures

Recommended measure table: `_Measures`.

The expressions below assume the semantic model names from `power_bi_model.md`:

- `FactCountryTransition`
- `DimCountry`
- `DimCluster`
- `FactClusterProfile`
- `FactClusterMetrics`

## Core KPI Measures

```DAX
Countries Analyzed =
DISTINCTCOUNT ( FactCountryTransition[iso3] )
```

```DAX
Cluster Count =
DISTINCTCOUNT ( FactCountryTransition[cluster_id] )
```

```DAX
Average Renewable Share =
DIVIDE ( AVERAGE ( FactCountryTransition[renewable_electricity_share_pct] ), 100 )
```

```DAX
Average Emissions per Capita =
AVERAGE ( FactCountryTransition[ghg_per_capita_t_co2eq_per_capita] )
```

```DAX
Average GDP per Capita =
AVERAGE ( FactCountryTransition[gdp_per_capita_constant_2015_usd] )
```

```DAX
Average Access to Electricity =
DIVIDE ( AVERAGE ( FactCountryTransition[access_to_electricity_pct] ), 100 )
```

## Renewable and Technology Mix Measures

```DAX
Average Renewable Capacity per Million People =
AVERAGE ( FactCountryTransition[renewable_capacity_per_million_people_mw] )
```

```DAX
Average Renewable Generation per Capita =
AVERAGE ( FactCountryTransition[renewable_generation_per_capita_kwh] )
```

```DAX
Average Solar Share =
DIVIDE ( AVERAGE ( FactCountryTransition[solar_share_of_renewable_capacity_pct] ), 100 )
```

```DAX
Average Wind Share =
DIVIDE ( AVERAGE ( FactCountryTransition[wind_share_of_renewable_capacity_pct] ), 100 )
```

```DAX
Average Hydropower Share =
DIVIDE ( AVERAGE ( FactCountryTransition[hydropower_share_of_renewable_capacity_pct] ), 100 )
```

```DAX
Average Bioenergy Geothermal Share =
DIVIDE ( AVERAGE ( FactCountryTransition[bioenergy_geothermal_share_of_renewable_capacity_pct] ), 100 )
```

```DAX
Average Renewable Capacity Additions =
AVERAGE ( FactCountryTransition[renewable_capacity_additions_2018_2023_mw_per_million_people] )
```

## Energy, Economy, and Emissions Measures

```DAX
Average Electricity Consumption per Capita =
AVERAGE ( FactCountryTransition[electricity_consumption_per_capita_kwh] )
```

```DAX
Average Total Energy Consumption per Capita =
AVERAGE ( FactCountryTransition[total_energy_consumption_per_capita_gj] )
```

```DAX
Average Energy Intensity of GDP =
AVERAGE ( FactCountryTransition[total_energy_intensity_of_gdp_mj_per_usd] )
```

```DAX
Average Net Energy Import Dependency =
DIVIDE ( AVERAGE ( FactCountryTransition[net_energy_import_dependency_pct] ), 100 )
```

```DAX
Average Carbon Intensity of GDP =
AVERAGE ( FactCountryTransition[ghg_per_gdp_t_co2eq_per_kusd] )
```

## Cluster Measures

```DAX
Countries in Cluster =
DISTINCTCOUNT ( FactCountryTransition[iso3] )
```

```DAX
Cluster Share of Countries =
DIVIDE (
    [Countries in Cluster],
    CALCULATE ( [Countries in Cluster], ALL ( DimCluster ) )
)
```

```DAX
Average Silhouette Score =
AVERAGE ( FactCountryTransition[silhouette_score] )
```

```DAX
Low Confidence Country Count =
COUNTROWS (
    FILTER (
        FactCountryTransition,
        FactCountryTransition[silhouette_score] < 0
    )
)
```

```DAX
Selected Cluster Name =
SELECTEDVALUE ( DimCluster[cluster_name], "All clusters" )
```

## Dynamic Ranking Measures

```DAX
Country Rank by Renewable Share =
RANKX (
    ALLSELECTED ( DimCountry[country_name] ),
    [Average Renewable Share],
    ,
    DESC,
    Dense
)
```

```DAX
Country Rank by Emissions per Capita =
RANKX (
    ALLSELECTED ( DimCountry[country_name] ),
    [Average Emissions per Capita],
    ,
    DESC,
    Dense
)
```

```DAX
Country Rank by GDP per Capita =
RANKX (
    ALLSELECTED ( DimCountry[country_name] ),
    [Average GDP per Capita],
    ,
    DESC,
    Dense
)
```

```DAX
Country Rank by Renewable Capacity =
RANKX (
    ALLSELECTED ( DimCountry[country_name] ),
    [Average Renewable Capacity per Million People],
    ,
    DESC,
    Dense
)
```

## Country Explorer Measures

```DAX
Selected Country =
SELECTEDVALUE ( DimCountry[country_name], "Select a country" )
```

```DAX
Selected Country Cluster =
SELECTEDVALUE ( FactCountryTransition[cluster_name], "No country selected" )
```

Same-cluster peer tables should use the selected country, cluster filter and business metrics already defined in this catalog. Avoid adding hidden dimensionality-reduction coordinates to the semantic model.

## Cluster Profile Measures

```DAX
Cluster Profile Z-Score =
AVERAGE ( FactClusterProfile[z_score_relative_to_global_mean] )
```

```DAX
Cluster Feature Mean =
AVERAGE ( FactClusterProfile[mean] )
```

```DAX
Cluster Feature Median =
AVERAGE ( FactClusterProfile[median] )
```

```DAX
Cluster Feature Missing % =
DIVIDE ( AVERAGE ( FactClusterProfile[missing_pct] ), 100 )
```

## Formatting Measures

```DAX
Renewable Share Label =
FORMAT ( [Average Renewable Share], "0.0%" )
```

```DAX
GDP per Capita Label =
"$" & FORMAT ( [Average GDP per Capita], "#,0" )
```

```DAX
Emissions per Capita Label =
FORMAT ( [Average Emissions per Capita], "0.0" ) & " t CO2e/person"
```
