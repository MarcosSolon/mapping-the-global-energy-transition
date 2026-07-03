# Executive Data Audit

Generated at: 2026-06-27T03:42:07+00:00

## Final Dataset

- Final number of countries/economies: 217
- Final analytical year: 2023
- Historical years preserved: 2015-2024
- Final rows: 2,170
- Final variables: 33

## Variables Available

| variable_name | definition | unit | source | transformation |
| --- | --- | --- | --- | --- |
| iso3 | ISO-3166 Alpha-3 country/economy code | code | World Bank Countries API | Canonical key |
| iso2 | ISO-3166 Alpha-2 country/economy code where available | code | World Bank Countries API | Metadata |
| country_name | Standard display country/economy name | text | World Bank Countries API | Metadata |
| region | World Bank region | text | World Bank Countries API | Metadata |
| income_group | World Bank income group | text | World Bank Countries API | Metadata |
| lending_type | World Bank lending type | text | World Bank Countries API | Metadata |
| longitude | Capital longitude from World Bank metadata | decimal degrees | World Bank Countries API | Metadata |
| latitude | Capital latitude from World Bank metadata | decimal degrees | World Bank Countries API | Metadata |
| year | Calendar year | year | All sources | Canonical key |
| is_analytical_anchor_year | Flag for the approved analytical anchor year 2023 | boolean | Project specification | Derived metadata flag |
| gdp_constant_2015_usd | GDP in constant 2015 US dollars | constant 2015 USD | World Bank WDI NY.GDP.MKTP.KD | Raw API value |
| gdp_per_capita_constant_2015_usd | GDP per capita in constant 2015 US dollars | constant 2015 USD/person | World Bank WDI NY.GDP.PCAP.KD | Raw API value |
| population | Total population | persons | World Bank WDI SP.POP.TOTL | Raw API value |
| access_to_electricity_pct | Access to electricity | percent of population, 0-100 | World Bank WDI EG.ELC.ACCS.ZS | Raw API value |
| renewable_capacity_gw | Installed renewable electricity capacity | GW | IRENASTAT | MW divided by 1000; grid connections summed |
| solar_capacity_gw | Installed solar electricity capacity | GW | IRENASTAT | MW divided by 1000; grid connections summed |
| wind_capacity_gw | Installed wind electricity capacity | GW | IRENASTAT | MW divided by 1000; grid connections summed |
| hydropower_capacity_gw | Installed renewable and mixed hydropower capacity | GW | IRENASTAT | MW divided by 1000; selected hydropower categories summed |
| bioenergy_capacity_gw | Installed bioenergy electricity capacity | GW | IRENASTAT | MW divided by 1000; grid connections summed |
| geothermal_capacity_gw | Installed geothermal electricity capacity | GW | IRENASTAT | MW divided by 1000; grid connections summed |
| renewable_generation_gwh | Renewable electricity generation | GWh | IRENASTAT | All-grid generation value |
| solar_generation_gwh | Solar electricity generation | GWh | IRENASTAT | Solar PV and solar thermal summed |
| wind_generation_gwh | Wind electricity generation | GWh | IRENASTAT | Onshore and offshore wind summed |
| hydropower_generation_gwh | Renewable and mixed hydropower generation | GWh | IRENASTAT | Selected hydropower categories summed |
| bioenergy_generation_gwh | Bioenergy electricity generation | GWh | IRENASTAT | Bioenergy subcategories summed |
| geothermal_generation_gwh | Geothermal electricity generation | GWh | IRENASTAT | All-grid generation value |
| ghg_total_mt_co2eq | Total greenhouse gas emissions | Mt CO2eq/year | EDGAR GHG emissions | Workbook value |
| ghg_per_capita_t_co2eq_per_capita | Greenhouse gas emissions per capita | t CO2eq/capita/year | EDGAR GHG emissions | Workbook value |
| ghg_per_gdp_t_co2eq_per_kusd | Greenhouse gas emissions intensity of GDP | t CO2eq/kUSD/year | EDGAR GHG emissions | Workbook value |
| electricity_net_generation_twh | Electricity net generation | TWh | U.S. EIA International energy | Billion kWh retained as TWh |
| electricity_net_consumption_twh | Electricity net consumption | TWh | U.S. EIA International energy | Billion kWh retained as TWh |
| total_energy_consumption_pj | Total energy consumption | PJ | U.S. EIA International energy | Quadrillion Btu multiplied by 1055.05585262 |
| total_energy_production_pj | Total energy production | PJ | U.S. EIA International energy | Quadrillion Btu multiplied by 1055.05585262 |

## Coverage Per Variable

| variable_name | non_missing_count | non_missing_pct | anchor_2023_missing_pct |
| --- | --- | --- | --- |
| iso3 | 2170 | 100.0 | 0.0 |
| iso2 | 2170 | 100.0 | 0.0 |
| country_name | 2170 | 100.0 | 0.0 |
| region | 2170 | 100.0 | 0.0 |
| income_group | 2170 | 100.0 | 0.0 |
| lending_type | 2170 | 100.0 | 0.0 |
| longitude | 2110 | 97.24 | 2.76 |
| latitude | 2110 | 97.24 | 2.76 |
| year | 2170 | 100.0 | 0.0 |
| is_analytical_anchor_year | 2170 | 100.0 | 0.0 |
| access_to_electricity_pct | 1935 | 89.17 | 0.92 |
| bioenergy_capacity_gw | 2020 | 93.09 | 6.91 |
| bioenergy_generation_gwh | 1836 | 84.61 | 5.99 |
| electricity_net_consumption_twh | 2020 | 93.09 | 6.91 |
| electricity_net_generation_twh | 2020 | 93.09 | 6.91 |
| gdp_constant_2015_usd | 2065 | 95.16 | 6.91 |
| gdp_per_capita_constant_2015_usd | 2065 | 95.16 | 6.91 |
| geothermal_capacity_gw | 2020 | 93.09 | 6.91 |
| geothermal_generation_gwh | 1836 | 84.61 | 5.99 |
| ghg_per_capita_t_co2eq_per_capita | 1960 | 90.32 | 9.68 |
| ghg_per_gdp_t_co2eq_per_kusd | 1950 | 89.86 | 10.14 |
| ghg_total_mt_co2eq | 1960 | 90.32 | 9.68 |
| hydropower_capacity_gw | 2020 | 93.09 | 6.91 |
| hydropower_generation_gwh | 1836 | 84.61 | 5.99 |
| population | 2170 | 100.0 | 0.0 |
| renewable_capacity_gw | 2020 | 93.09 | 6.91 |
| renewable_generation_gwh | 1836 | 84.61 | 5.99 |
| solar_capacity_gw | 2020 | 93.09 | 6.91 |
| solar_generation_gwh | 1836 | 84.61 | 5.99 |
| total_energy_consumption_pj | 2050 | 94.47 | 5.53 |
| total_energy_production_pj | 2050 | 94.47 | 5.53 |
| wind_capacity_gw | 2020 | 93.09 | 6.91 |
| wind_generation_gwh | 1836 | 84.61 | 5.99 |

## Countries or Source Entities Excluded

The master spine keeps canonical World Bank non-aggregate countries/economies. Source entities outside that spine, aggregates, and international transport categories were excluded from source merges.

| source | source_identifier | source_label | exclusion_reason |
| --- | --- | --- | --- |
| EDGAR GHG GHG_per_GDP_by_country | AIA | Anguilla | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | COK | Cook Islands | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | EU27 | EU27 | aggregate_or_international_transport |
| EDGAR GHG GHG_per_GDP_by_country | FLK | Falkland Islands | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | GUF | French Guiana | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | GLOBAL TOTAL | GLOBAL TOTAL | aggregate_or_international_transport |
| EDGAR GHG GHG_per_GDP_by_country | GLP | Guadeloupe | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | MTQ | Martinique | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | REU | Réunion | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | SHN | Saint Helena, Ascension and Tristan da Cunha | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | SPM | Saint Pierre and Miquelon | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | SCG | Serbia and Montenegro | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | TWN | Taiwan | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country | ESH | Western Sahara | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_GDP_by_country |  |  | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | AIA | Anguilla | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | COK | Cook Islands | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | EU27 | EU27 | aggregate_or_international_transport |
| EDGAR GHG GHG_per_capita_by_country | FLK | Falkland Islands | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | GUF | French Guiana | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | GLOBAL TOTAL | GLOBAL TOTAL | aggregate_or_international_transport |
| EDGAR GHG GHG_per_capita_by_country | GLP | Guadeloupe | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | MTQ | Martinique | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | REU | Réunion | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | SHN | Saint Helena, Ascension and Tristan da Cunha | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | SPM | Saint Pierre and Miquelon | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | SCG | Serbia and Montenegro | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | TWN | Taiwan | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country | ESH | Western Sahara | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_per_capita_by_country |  |  | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | AIA | Anguilla | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | COK | Cook Islands | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | EU27 | EU27 | aggregate_or_international_transport |
| EDGAR GHG GHG_totals_by_country | FLK | Falkland Islands | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | GUF | French Guiana | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | GLOBAL TOTAL | GLOBAL TOTAL | aggregate_or_international_transport |
| EDGAR GHG GHG_totals_by_country | GLP | Guadeloupe | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | AIR | International Aviation | aggregate_or_international_transport |
| EDGAR GHG GHG_totals_by_country | SEA | International Shipping | aggregate_or_international_transport |
| EDGAR GHG GHG_totals_by_country | MTQ | Martinique | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | REU | Réunion | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | SHN | Saint Helena, Ascension and Tristan da Cunha | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | SPM | Saint Pierre and Miquelon | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | SCG | Serbia and Montenegro | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | TWN | Taiwan | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country | ESH | Western Sahara | source_code_not_in_canonical_spine |
| EDGAR GHG GHG_totals_by_country |  |  | source_code_not_in_canonical_spine |
| IRENA capacity |  | Anguilla | unmapped_to_canonical_spine |
| IRENA capacity |  | BES Islands | unmapped_to_canonical_spine |
| IRENA capacity |  | Chinese Taipei | unmapped_to_canonical_spine |
| IRENA capacity |  | Cook Is | unmapped_to_canonical_spine |
| IRENA capacity |  | Eurasia | aggregate_or_region |
| IRENA capacity |  | Falklands Malv | unmapped_to_canonical_spine |
| IRENA capacity |  | Fr Guiana | unmapped_to_canonical_spine |
| IRENA capacity |  | Fr Polynesia | unmapped_to_canonical_spine |
| IRENA capacity |  | Guadeloupe | unmapped_to_canonical_spine |
| IRENA capacity |  | Marshall Is | unmapped_to_canonical_spine |
| IRENA capacity |  | Martinique | unmapped_to_canonical_spine |
| IRENA capacity |  | Mayotte | unmapped_to_canonical_spine |
| IRENA capacity |  | Montserrat | unmapped_to_canonical_spine |
| IRENA capacity |  | New Caledon | unmapped_to_canonical_spine |
| IRENA capacity |  | Niue | unmapped_to_canonical_spine |
| IRENA capacity |  | Oceania | aggregate_or_region |
| IRENA capacity |  | Reunion | unmapped_to_canonical_spine |
| IRENA capacity |  | Somalia | unmapped_to_canonical_spine |
| IRENA capacity |  | South Georgia | unmapped_to_canonical_spine |
| IRENA capacity |  | St Barth | unmapped_to_canonical_spine |
| IRENA capacity |  | St Maarten | unmapped_to_canonical_spine |
| IRENA capacity |  | St Pierre Mq | manual_alias_not_in_canonical_spine:SPM |
| IRENA capacity |  | Tokelau | unmapped_to_canonical_spine |
| IRENA capacity |  | Turks Caicos | unmapped_to_canonical_spine |
| IRENA generation |  | Anguilla | unmapped_to_canonical_spine |
| IRENA generation |  | Bonaire, Sint Eustatius and Saba | unmapped_to_canonical_spine |
| IRENA generation |  | Chinese Taipei | unmapped_to_canonical_spine |
| IRENA generation |  | Cook Islands (the) | unmapped_to_canonical_spine |
| IRENA generation |  | Falkland Islands (Malvinas) | unmapped_to_canonical_spine |
| IRENA generation |  | French Guiana | unmapped_to_canonical_spine |
| IRENA generation |  | Guadeloupe | unmapped_to_canonical_spine |
| IRENA generation |  | Martinique | unmapped_to_canonical_spine |
| IRENA generation |  | Mayotte | unmapped_to_canonical_spine |
| IRENA generation |  | Montserrat | unmapped_to_canonical_spine |
| IRENA generation |  | Niue | unmapped_to_canonical_spine |
| IRENA generation |  | Réunion | unmapped_to_canonical_spine |
| IRENA generation |  | Saint Barthélemy | unmapped_to_canonical_spine |
| IRENA generation |  | Saint Martin (French Part) | unmapped_to_canonical_spine |
| IRENA generation |  | Saint Pierre and Miquelon | manual_alias_not_in_canonical_spine:SPM |
| IRENA generation |  | Somalia | unmapped_to_canonical_spine |
| IRENA generation |  | South Georgia and the South Sandwich Islands | unmapped_to_canonical_spine |
| IRENA generation |  | Tokelau | unmapped_to_canonical_spine |
| IRENA generation |  | United Kingdom of Great Britain and Northern Ireland (the) | unmapped_to_canonical_spine |
| U.S. EIA International | AFRC | Electricity net consumption, Africa, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ATA | Electricity net consumption, Antarctica, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ASOC | Electricity net consumption, Asia & Oceania, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP11 | Electricity net consumption, Australia and New Zealand, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP13 | Electricity net consumption, Brazil, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP14 | Electricity net consumption, Canada, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | CSAM | Electricity net consumption, Central & South America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP15 | Electricity net consumption, China, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | COK | Electricity net consumption, Cook Islands, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP24 | Electricity net consumption, Eastern Europe and Eurasia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EURA | Electricity net consumption, Eurasia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EURO | Electricity net consumption, Europe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EU27 | Electricity net consumption, European Union, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | FLK | Electricity net consumption, Falkland Islands, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | CSK | Electricity net consumption, Former Czechoslovakia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SCG | Electricity net consumption, Former Serbia and Montenegro, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SUN | Electricity net consumption, Former U.S.S.R., Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | YUG | Electricity net consumption, Former Yugoslavia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | GUF | Electricity net consumption, French Guiana, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | DDR | Electricity net consumption, Germany, East, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | DEUW | Electricity net consumption, Germany, West, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | GLP | Electricity net consumption, Guadeloupe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | HITZ | Electricity net consumption, Hawaiian Trade Zone, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP12 | Electricity net consumption, IEO - Africa, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP19 | Electricity net consumption, IEO - Middle East, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP16 | Electricity net consumption, India, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP17 | Electricity net consumption, Japan, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | XKS | Electricity net consumption, Kosovo, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | MTQ | Electricity net consumption, Martinique, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP18 | Electricity net consumption, Mexico, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | MIDE | Electricity net consumption, Middle East, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | MSR | Electricity net consumption, Montserrat, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NLDA | Electricity net consumption, Netherlands Antilles, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NIU | Electricity net consumption, Niue, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NOEC | Electricity net consumption, Non-OECD, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPNO | Electricity net consumption, Non-OPEC, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NOAM | Electricity net consumption, North America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OEAO | Electricity net consumption, OECD - Asia And Oceania, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OEEU | Electricity net consumption, OECD - Europe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OENA | Electricity net consumption, OECD - North America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OECD | Electricity net consumption, OECD, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPAF | Electricity net consumption, OPEC - Africa, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPSA | Electricity net consumption, OPEC - South America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPEC | Electricity net consumption, OPEC, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP22 | Electricity net consumption, Other Americas, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP23 | Electricity net consumption, Other Asia-Pacific, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | PERG | Electricity net consumption, Persian Gulf, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | REU | Electricity net consumption, Reunion, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP25 | Electricity net consumption, Russia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SHN | Electricity net consumption, Saint Helena, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SPM | Electricity net consumption, Saint Pierre and Miquelon, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP26 | Electricity net consumption, South Korea and other OECD Asia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | TWN | Electricity net consumption, Taiwan, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | USIQ | Electricity net consumption, U.S. Pacific Islands, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP27 | Electricity net consumption, United States, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WAK | Electricity net consumption, Wake Island, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP21 | Electricity net consumption, Western Europe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ESH | Electricity net consumption, Western Sahara, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WORL | Electricity net consumption, World, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | AFRC | Electricity net generation, Africa, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ATA | Electricity net generation, Antarctica, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ASOC | Electricity net generation, Asia & Oceania, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP11 | Electricity net generation, Australia and New Zealand, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP13 | Electricity net generation, Brazil, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP14 | Electricity net generation, Canada, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | CSAM | Electricity net generation, Central & South America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP15 | Electricity net generation, China, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | COK | Electricity net generation, Cook Islands, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP24 | Electricity net generation, Eastern Europe and Eurasia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EURA | Electricity net generation, Eurasia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EURO | Electricity net generation, Europe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EU27 | Electricity net generation, European Union, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | FLK | Electricity net generation, Falkland Islands, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | CSK | Electricity net generation, Former Czechoslovakia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SCG | Electricity net generation, Former Serbia and Montenegro, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SUN | Electricity net generation, Former U.S.S.R., Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | YUG | Electricity net generation, Former Yugoslavia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | GUF | Electricity net generation, French Guiana, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | DDR | Electricity net generation, Germany, East, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | DEUW | Electricity net generation, Germany, West, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | GLP | Electricity net generation, Guadeloupe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | HITZ | Electricity net generation, Hawaiian Trade Zone, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP12 | Electricity net generation, IEO - Africa, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP19 | Electricity net generation, IEO - Middle East, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP16 | Electricity net generation, India, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP17 | Electricity net generation, Japan, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | XKS | Electricity net generation, Kosovo, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | MTQ | Electricity net generation, Martinique, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP18 | Electricity net generation, Mexico, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | MIDE | Electricity net generation, Middle East, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | MSR | Electricity net generation, Montserrat, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NLDA | Electricity net generation, Netherlands Antilles, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NIU | Electricity net generation, Niue, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NOEC | Electricity net generation, Non-OECD, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPNO | Electricity net generation, Non-OPEC, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | NOAM | Electricity net generation, North America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OEAO | Electricity net generation, OECD - Asia And Oceania, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OEEU | Electricity net generation, OECD - Europe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OENA | Electricity net generation, OECD - North America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OECD | Electricity net generation, OECD, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPAF | Electricity net generation, OPEC - Africa, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPSA | Electricity net generation, OPEC - South America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | OPEC | Electricity net generation, OPEC, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP22 | Electricity net generation, Other Americas, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP23 | Electricity net generation, Other Asia-Pacific, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | PERG | Electricity net generation, Persian Gulf, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | REU | Electricity net generation, Reunion, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP25 | Electricity net generation, Russia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SHN | Electricity net generation, Saint Helena, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | SPM | Electricity net generation, Saint Pierre and Miquelon, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP26 | Electricity net generation, South Korea and other OECD Asia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | TWN | Electricity net generation, Taiwan, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | USIQ | Electricity net generation, U.S. Pacific Islands, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP27 | Electricity net generation, United States, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WAK | Electricity net generation, Wake Island, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP21 | Electricity net generation, Western Europe, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ESH | Electricity net generation, Western Sahara, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WORL | Electricity net generation, World, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | AFRC | Total energy consumption, Africa, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ATA | Total energy consumption, Antarctica, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | ASOC | Total energy consumption, Asia & Oceania, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP11 | Total energy consumption, Australia and New Zealand, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP13 | Total energy consumption, Brazil, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP14 | Total energy consumption, Canada, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | CSAM | Total energy consumption, Central & South America, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP15 | Total energy consumption, China, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | COK | Total energy consumption, Cook Islands, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | WP24 | Total energy consumption, Eastern Europe and Eurasia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EURA | Total energy consumption, Eurasia, Annual | aggregate_or_not_in_canonical_spine |
| U.S. EIA International | EURO | Total energy consumption, Europe, Annual | aggregate_or_not_in_canonical_spine |

## Variables Removed

No approved source variable required for the master dataset was removed. Sub-technology and sector fields not listed in the acquisition manual were retained only in raw files and were not promoted into the master table.
