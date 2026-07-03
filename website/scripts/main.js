(function () {
  "use strict";

  const DATA_PATHS = {
    clustered: "assets/data/clustered_dataset.csv",
    clusterSummary: "assets/data/cluster_summary.csv",
    clusterMetrics: "assets/data/cluster_metrics.csv",
    clusterProfiles: "assets/data/cluster_profiles.csv",
    missing: "assets/data/missing_by_feature.csv",
    correlations: "assets/data/strongest_correlations.csv"
  };

  const CONTACT_LINKS = {
    github: { href: "https://github.com/MarcosSolon", status: "ready" },
    linkedin: { href: "https://www.linkedin.com/in/marcos-solon-b6027a266/", status: "ready" },
    portfolio: { href: "https://site-rouge-zeta.vercel.app", status: "ready" },
    email: { href: "mailto:marcossollon@gmail.com", status: "ready" }
  };

  const COLORS = {
    blue: "#12375A",
    green: "#2F8466",
    teal: "#3D8797",
    gray: "#667586",
    lightGray: "#EEF3F4",
    amber: "#C7923D",
    line: "#D7DEE2",
    ink: "#0A111C",
    muted: "#667586",
    clusters: {
      1: "#12375A",
      2: "#2F8466",
      3: "#C7923D"
    }
  };

  const PEER_DISTANCE_FEATURES = [
    "access_to_electricity_pct",
    "gdp_per_capita_constant_2015_usd",
    "renewable_capacity_per_million_people_mw",
    "renewable_capacity_per_billion_gdp_mw",
    "renewable_generation_per_capita_kwh",
    "renewable_electricity_share_pct",
    "solar_share_of_renewable_capacity_pct",
    "wind_share_of_renewable_capacity_pct",
    "hydropower_share_of_renewable_capacity_pct",
    "bioenergy_geothermal_share_of_renewable_capacity_pct",
    "renewable_capacity_additions_2018_2023_mw_per_million_people",
    "electricity_consumption_per_capita_kwh",
    "total_energy_consumption_per_capita_gj",
    "total_energy_intensity_of_gdp_mj_per_usd",
    "net_energy_import_dependency_pct",
    "ghg_per_capita_t_co2eq_per_capita",
    "ghg_per_gdp_t_co2eq_per_kusd"
  ];

  const I18N = {
    en: {
      htmlLang: "en",
      locale: "en-US",
      ogLocale: "en_US",
      pageTitle: "Mapping the Global Energy Transition",
      metaDescription: "A cluster-based analysis of renewable energy, electricity systems, emissions, and economic development.",
      skipLink: "Skip to content",
      primaryNavigationAria: "Primary navigation",
      homeAria: "Mapping the Global Energy Transition home",
      languageSelectorAria: "Language selector",
      chapterNavigationAria: "Chapter navigation",
      brandName: "Energy Transition Atlas",
      headerMeta: "A data science field guide",
      countryExplorer: "Country Explorer",
      menu: "Menu",
      navBrief: "Brief",
      navContext: "Context",
      navData: "Data",
      navMethod: "Method",
      navModel: "Model",
      navProfiles: "Profiles",
      navExplorer: "Explorer",
      navInsights: "Insights",
      navLimits: "Limits",
      navSources: "Sources",
      status: "Interface language set to English.",
      heroEyebrow: "Global Energy Transition Profiles",
      heroTitle: "Mapping the Global Energy Transition",
      heroAuthorAria: "Project author",
      heroByline: "By Marcos Solon",
      heroAuthorRole: "Data Analyst • BI Analyst • Data Scientist",
      heroSubtitle: "A Profile-Based Analysis of Renewable Energy, Electricity Systems, Emissions and Economic Development",
      heroIntro: "Explore how 217 countries and economies group into energy-transition profiles shaped by renewable power, electricity systems, emissions and economic context.",
      ctaRead: "Read the story",
      ctaExplore: "Explore countries",
      summaryEyebrow: "Executive Summary",
      summaryTitle: "The energy transition is not one race.",
      summaryP1: "This project groups 217 countries and economies into three transition profiles. The goal is not to rank winners and laggards, but to compare the patterns behind national energy systems.",
      summaryP2: "The model uses comparable indicators such as renewable share, technology mix, energy intensity and emissions per person. Raw country-size totals were excluded, and the moderate cluster separation is treated as a limitation, not hidden as certainty.",
      kpiGridAria: "Project summary metrics",
      kpiCountries: "Countries and economies",
      kpiClusters: "Transition profiles",
      kpiRenewableShare: "Average renewable electricity share",
      kpiEmissions: "Average emissions per capita",
      mapTitle: "Where each profile appears",
      mapBody: "The profiles are global. No single region owns one transition pattern.",
      worldMapAria: "World map colored by profile",
      clusterDistTitle: "Most countries sit in two broad profiles",
      clusterDistBody: "The advanced capacity profile is smaller. Hydro and solar-leaning profiles contain most countries.",
      clusterDistributionAria: "Profile distribution chart",
      topRenewableTitle: "High renewable share is often hydro-driven",
      topRenewableBody: "The top renewable-share countries are mostly hydro systems, with a few high-capacity leaders.",
      topRenewableAria: "Top countries by renewable share",
      whyEyebrow: "Why This Project",
      whyTitle: "A single ranking misses the shape of the transition.",
      whyBody: "A ranking can show who is higher on one metric. It cannot show why countries with similar renewable shares may rely on different technologies, face different demand levels, or carry different emissions profiles.",
      insightBusinessTitle: "Business problem",
      insightBusinessBody: "Decision makers need a compact way to compare transition patterns without reducing countries to one score.",
      insightAnalyticalTitle: "Analytical challenge",
      insightAnalyticalBody: "Renewable share, technology mix, electricity access, emissions and income do not move in one direction together.",
      insightClusteringTitle: "Why clustering",
      insightClusteringBody: "Clustering groups countries by measured similarity without requiring a target variable or making a forecast.",
      dataEyebrow: "The Data",
      dataTitle: "Four official sources, one country-level view.",
      dataBody: "The analysis combines official datasets into a validated country table. The website reads the final clustered outputs and does not rebuild or alter the analysis.",
      coverageLabel: "Coverage",
      roleLabel: "Role",
      sourceWorldBankBody: "Country metadata, population, GDP, GDP per capita and electricity access.",
      sourceWorldBankCoverage: "Country-year spine and socioeconomic indicators",
      sourceWorldBankRole: "Development and economic context",
      sourceIrenaBody: "Renewable capacity and generation by technology.",
      sourceIrenaCoverage: "Solar, wind, hydropower, bioenergy and geothermal",
      sourceIrenaRole: "Renewable technology mix and transition momentum",
      sourceEdgarBody: "Greenhouse gas emissions and emissions-intensity indicators.",
      sourceEdgarCoverage: "Total, per-capita and GDP-intensity emissions",
      sourceEdgarRole: "Carbon footprint and emissions intensity",
      sourceEiaBody: "Electricity generation, electricity consumption, energy production and energy consumption.",
      sourceEiaCoverage: "Annual international energy indicators",
      sourceEiaRole: "Electricity, energy demand and energy security",
      methodEyebrow: "Methodology",
      methodTitle: "How the analysis moves from data to profiles.",
      methodBody: "The workflow separates source data, engineered indicators, model inputs and presentation outputs. That separation makes the project easier to audit and easier to explain.",
      methodTimelineAria: "Project methodology pipeline",
      stepDataAcquisition: "Data Acquisition",
      stepCleaning: "Cleaning",
      stepIntegration: "Integration",
      stepEda: "EDA",
      stepFeatureEngineering: "Feature Engineering",
      stepFeatureSelection: "Feature Selection",
      stepScaling: "Standardization",
      stepHierarchical: "Hierarchical Clustering",
      stepKmeans: "K-Means",
      stepValidation: "Validation",
      stepBi: "BI Specification",
      stepStorytelling: "Storytelling",
      edaEyebrow: "Exploratory Analysis",
      edaTitle: "The EDA changed what went into the model.",
      edaBody: "Exploratory analysis showed that raw totals mostly measure country size. The model therefore uses ratios, shares, intensities and per-capita indicators. Outliers were documented rather than removed because unusual energy systems can represent real profiles.",
      missingTitle: "Where coverage is thinnest",
      missingBody: "Renewable share and intensity measures have the largest gaps. Imputation occurs only inside clustering.",
      missingChartAria: "Missingness by feature chart",
      correlationTitle: "Why raw totals were avoided",
      correlationBody: "Large system totals move together, so the model relies on comparable indicators instead.",
      correlationChartAria: "Correlation chart",
      featuresEyebrow: "Feature Engineering",
      featuresTitle: "The model compares intensity, not size.",
      featuresBody: "The clustering-ready dataset uses 17 selected features. They describe how energy systems behave relative to population, GDP and electricity mix: capacity per person, renewable share, technology mix, energy demand, energy security and emissions. Capacity per person and renewable generation per person were both retained because infrastructure stock and delivered output are different signals.",
      featurePerCapitaTitle: "Per-capita",
      featurePerCapitaBody: "Renewable capacity, renewable generation, electricity and energy demand.",
      featureSharesTitle: "Shares",
      featureSharesBody: "Renewable electricity share and renewable technology shares.",
      featureIntensityTitle: "Intensity",
      featureIntensityBody: "Capacity per GDP, energy intensity of GDP and emissions intensity.",
      featureSecurityTitle: "Security",
      featureSecurityBody: "Net energy import dependency as an energy-system exposure proxy.",
      clusteringEyebrow: "Clustering",
      clusteringTitle: "Three profiles balance clarity and robustness.",
      clusteringBody: "K=2 separated countries more cleanly on one metric, but it reduced the story to a binary split. Higher K values created very small groups. K=3 was selected as the clearest non-binary segmentation, using StandardScaler to keep indicators comparable without isolating outlier countries as their own profiles.",
      metricScaler: "Standardization",
      metricRecommendedK: "Recommended K",
      metricSilhouette: "Silhouette",
      metricDavies: "Davies-Bouldin",
      metricCalinski: "Calinski-Harabasz",
      metricsChartTitle: "Why three profiles were selected",
      metricsChartBody: "K=2 is too coarse. Higher K values fragment into very small groups.",
      metricsChartAria: "Clustering metrics by K chart",
      clusteringNote: "Read the clusters as broad profiles. Separation is moderate, so boundary countries can resemble more than one group.",
      clustersEyebrow: "Profiles from Clustering",
      clustersTitle: "What differentiates the profiles.",
      clustersBody: "Each profile is defined by the indicators that stand above or below the global mean. The labels are descriptive shortcuts, not rankings or policy grades.",
      heatmapTitle: "Which features define each profile",
      heatmapBody: "Green values are above the global mean. Orange values are below. Compare profiles, not rankings.",
      heatmapAria: "Profile heatmap",
      explorerEyebrow: "Interactive Country Explorer",
      explorerTitle: "Start with a country, then find comparable peers.",
      explorerBody: "Use the selector to see how one country compares with its profile and which peers have the most similar feature pattern.",
      explorerFiltersAria: "Country explorer filters",
      countryLabel: "Country",
      clusterLabel: "Profile",
      technologyTitle: "What structures the renewable mix",
      technologyBody: "Capacity shares show whether the country leans toward solar, wind, hydro or smaller renewable technologies.",
      technologyChartAria: "Technology mix chart",
      countryCompareTitle: "Where the country differs from its profile",
      countryCompareBody: "Indexed values compare the selected country with the average of its assigned profile.",
      countryCompareAria: "Country comparison chart",
      peerChartTitle: "Which countries look most similar",
      peerChartBody: "Smaller profile distance means the countries are closer across the clustering indicators.",
      peerChartAria: "Nearest peer distance chart",
      peerPanelTitle: "Closest peers within the same profile",
      peerPanelBody: "Use this as a similarity guide, not as a performance ranking or policy recommendation.",
      findingsEyebrow: "Key Findings",
      findingsTitle: "Three patterns stand out.",
      findingCapacityTitle: "Capacity leaders are a small, high-intensity group.",
      findingCapacityBody: "This profile combines high renewable capacity per person, recent build-out, higher income and stronger renewable generation per person.",
      findingHydroTitle: "Hydropower explains many high renewable shares.",
      findingHydroBody: "Many renewable-heavy electricity systems are defined less by new technology mix and more by hydropower dominance.",
      findingSolarTitle: "Solar-heavy capacity can precede high renewable share.",
      findingSolarBody: "Some countries have solar-heavy renewable capacity but still show below-average renewable electricity share in the anchor year.",
      implicationsEyebrow: "Business Implications",
      implicationsTitle: "Use profiles to ask better questions.",
      implicationsP1: "Governments, investors and analysts can use the profiles to narrow the diagnosis: Is the main issue capacity, technology mix, emissions intensity, energy demand or economic context?",
      implicationsP2: "The result is not a policy prescription. It is a segmentation layer for comparing peers and structuring more focused analysis.",
      limitationsEyebrow: "Limitations",
      limitationsTitle: "How to read the results responsibly.",
      limitationsBody: "The profiles summarize measured similarity in one analytical year. They do not explain causality, rank policy quality or forecast future progress.",
      limitAnchorTitle: "Anchor year",
      limitAnchorBody: "The clustering reflects the 2023 analytical anchor year, not a full dynamic trajectory.",
      limitCoverageTitle: "Coverage",
      limitCoverageBody: "The dataset covers countries and economies available in the approved official sources. Coverage is not identical across every indicator.",
      limitMissingTitle: "Missing values",
      limitMissingBody: "Missing values were documented and imputed only during the clustering stage to preserve country coverage, which can pull incomplete cases toward the median profile.",
      limitAssumptionsTitle: "Cluster assumptions",
      limitAssumptionsBody: "The clustering method favors compact groups in the model feature space. Real transition pathways may be continuous rather than naturally separated.",
      limitInterpretationTitle: "Interpretation limits",
      limitInterpretationBody: "Clusters are analytical profiles, not official classifications, policy recommendations, forecasts or causal explanations.",
      futureEyebrow: "Future Work",
      futureTitle: "Natural next extensions.",
      futureLongitudinal: "Longitudinal clustering",
      futureRefresh: "Annual data refresh",
      futureSensitivity: "Feature sensitivity testing",
      futurePolicy: "Policy indicator enrichment",
      futureRegional: "Regional deep dives",
      futureCaseStudies: "Country case studies",
      sourcesEyebrow: "Sources",
      sourcesTitle: "Official sources used in the analysis.",
      sourcesBody: "World Bank, IRENA, EDGAR and U.S. Energy Information Administration. The cover image uses the official project visual assets supplied for this publication. Source names are presented as text labels rather than official logo assets.",
      footerProjectKicker: "Energy Transition Atlas",
      footerProjectTitle: "Mapping the Global Energy Transition",
      footerProjectBody: "A publication-style data science analysis built from official sources, transparent feature engineering and validated clustering outputs.",
      footerAuthorKicker: "Author",
      footerAuthorRole: "Data Analyst • BI Analyst • Data Scientist",
      authorLinksAria: "Author links",
      footerGithub: "GitHub",
      footerLinkedin: "LinkedIn",
      footerPortfolio: "Portfolio",
      footerEmail: "Email",
      githubAria: "GitHub profile",
      linkedinAria: "LinkedIn profile",
      portfolioAria: "Portfolio website",
      emailAria: "Email Marcos Solon",
      footerMetadataKicker: "Publication Metadata",
      datasetVersionLabel: "Dataset version",
      datasetVersionValue: "2023 analytical anchor",
      methodologyVersionLabel: "Methodology version",
      methodologyVersionValue: "Audited clustering pipeline v1.0",
      lastUpdateLabel: "Last update",
      lastUpdateValue: "July 2, 2026",
      footerCopyright: "© 2026 Marcos Solon. Published as a professional data science analysis.",
      footerReferenceAria: "Footer reference links",
      footerSources: "Data Sources",
      footerMethodology: "Methodology",
      footerLimitations: "Limitations",
      countrySingular: "country",
      countryPlural: "countries",
      sampleLabel: "of sample",
      allClusters: "All profiles",
      selectedCountry: "Selected Country",
      renewableShare: "Renewable share",
      gdpPerCapita: "GDP per capita",
      emissionsPerCapita: "Emissions per capita",
      electricityPerCapita: "Electricity per capita",
      clusterAverage: "Profile average",
      indexedScore: "Indexed score (0-100)",
      candidateK: "Candidate K",
      profileDistance: "Profile distance",
      profileDistanceStandardized: "Profile distance (standardized)",
      region: "Region",
      incomeGroup: "Income group",
      missing: "Missing",
      whatToNotice: "What to notice:",
      watchpoint: "Watchpoint:",
      representativeCountries: "Representative countries:",
      notAvailable: "n/a",
      plotlyFallback: "Plotly could not be loaded. Confirm that plotly/plotly.min.js exists.",
      dataErrorPrefix: "The site shell loaded, but chart data could not be loaded:",
      dataErrorSuffix: "Run the site through a local HTTP server rather than opening the file directly.",
      featureLabels: {
        access_to_electricity_pct: "Electricity access",
        gdp_per_capita_constant_2015_usd: "GDP per capita",
        renewable_capacity_per_million_people_mw: "Renewable capacity / M people",
        renewable_capacity_per_billion_gdp_mw: "Renewable capacity / GDP",
        renewable_capacity_gw: "Renewable capacity",
        renewable_generation_per_capita_kwh: "Renewable generation / person",
        renewable_generation_gwh: "Renewable generation",
        renewable_electricity_share_pct: "Renewable electricity share",
        electricity_net_consumption_twh: "Electricity net consumption",
        electricity_net_generation_twh: "Electricity net generation",
        solar_share_of_renewable_capacity_pct: "Solar share",
        solar_capacity_gw: "Solar capacity",
        solar_generation_gwh: "Solar generation",
        wind_share_of_renewable_capacity_pct: "Wind share",
        wind_capacity_gw: "Wind capacity",
        wind_generation_gwh: "Wind generation",
        hydropower_share_of_renewable_capacity_pct: "Hydropower share",
        hydropower_capacity_gw: "Hydropower capacity",
        hydropower_generation_gwh: "Hydropower generation",
        bioenergy_geothermal_share_of_renewable_capacity_pct: "Bioenergy + geothermal",
        geothermal_capacity_gw: "Geothermal capacity",
        geothermal_generation_gwh: "Geothermal generation",
        renewable_capacity_additions_2018_2023_mw_per_million_people: "2018-2023 additions",
        electricity_consumption_per_capita_kwh: "Electricity consumption / person",
        total_energy_consumption_per_capita_gj: "Energy consumption / person",
        total_energy_consumption_pj: "Total energy consumption",
        total_energy_intensity_of_gdp_mj_per_usd: "Energy intensity of GDP",
        net_energy_import_dependency_pct: "Net import dependency",
        ghg_total_mt_co2eq: "Total GHG emissions",
        ghg_per_capita_t_co2eq_per_capita: "Emissions / person",
        ghg_per_gdp_t_co2eq_per_kusd: "Emissions / GDP"
      },
      clusterNames: {
        1: "Advanced Renewable Capacity Leaders",
        2: "Hydro-Renewable Electricity Systems",
        3: "Solar-Leaning Low-Renewable-Share Systems"
      },
      clusterShortNames: {
        1: "Capacity leaders",
        2: "Hydro-renewable",
        3: "Solar-leaning"
      },
      clusterDescriptions: {
        1: "A small profile with high renewable capacity per person, strong recent build-out and higher GDP per capita.",
        2: "A broad profile where hydropower carries much of the renewable electricity signal.",
        3: "The largest profile, marked by solar-heavy capacity mixes and lower renewable electricity share in the 2023 anchor year."
      },
      clusterStrengths: {
        1: "High renewable infrastructure intensity and delivered renewable generation per person.",
        2: "Above-average renewable electricity share supported by hydro-heavy capacity.",
        3: "Clear solar orientation across a large and geographically mixed group."
      },
      clusterChallenges: {
        1: "This is the smallest and least separated profile, so boundary countries need careful interpretation.",
        2: "Many countries in this profile have lower GDP per capita and electricity use per person.",
        3: "Solar capacity share has not yet translated into above-average renewable electricity share."
      },
      technologyLabels: {
        solar: "Solar",
        wind: "Wind",
        hydro: "Hydro",
        bioGeo: "Bio + Geo"
      },
      comparisonMetrics: {
        renewableShare: "Renewable share",
        renewableCapacity: "Renewable capacity",
        emissions: "Emissions",
        gdpPerCapita: "GDP per capita"
      },
      regionLabels: {
        "East Asia & Pacific": "East Asia & Pacific",
        "Europe & Central Asia": "Europe & Central Asia",
        "Latin America & Caribbean": "Latin America & Caribbean",
        "Middle East, North Africa, Afghanistan & Pakistan": "Middle East, North Africa, Afghanistan & Pakistan",
        "North America": "North America",
        "South Asia": "South Asia",
        "Sub-Saharan Africa": "Sub-Saharan Africa"
      },
      incomeLabels: {
        "High income": "High income",
        "Low income": "Low income",
        "Lower middle income": "Lower middle income",
        "Not classified": "Not classified",
        "Upper middle income": "Upper middle income"
      }
    },
    fr: {
      htmlLang: "fr",
      locale: "fr-FR",
      ogLocale: "fr_FR",
      pageTitle: "Cartographier la transition énergétique mondiale",
      metaDescription: "Une analyse par clustering des énergies renouvelables, des systèmes électriques, des émissions et du développement économique.",
      skipLink: "Aller au contenu",
      primaryNavigationAria: "Navigation principale",
      homeAria: "Retour à l’accueil de Cartographier la transition énergétique mondiale",
      languageSelectorAria: "Sélecteur de langue",
      chapterNavigationAria: "Navigation par chapitre",
      brandName: "Atlas de la transition énergétique",
      headerMeta: "Repères de data science",
      countryExplorer: "Explorateur de pays",
      menu: "Menu",
      navBrief: "Synthèse",
      navContext: "Contexte",
      navData: "Données",
      navMethod: "Méthode",
      navModel: "Modèle",
      navProfiles: "Profils",
      navExplorer: "Explorer",
      navInsights: "Enseignements",
      navLimits: "Limites",
      navSources: "Sources",
      status: "Interface passée en français.",
      heroEyebrow: "Profils mondiaux de transition énergétique",
      heroTitle: "Cartographier la transition énergétique mondiale",
      heroAuthorAria: "Auteur du projet",
      heroByline: "Par Marcos Solon",
      heroAuthorRole: "Data Analyst • BI Analyst • Data Scientist",
      heroSubtitle: "Analyse par profils des énergies renouvelables, des systèmes électriques, des émissions et du développement économique",
      heroIntro: "Découvrez comment 217 pays et économies se répartissent en profils de transition énergétique structurés par les renouvelables, les systèmes électriques, les émissions et le contexte économique.",
      ctaRead: "Lire l’analyse",
      ctaExplore: "Explorer les pays",
      summaryEyebrow: "Synthèse exécutive",
      summaryTitle: "La transition énergétique n’est pas une course unique.",
      summaryP1: "Ce projet regroupe 217 pays et économies en trois profils de transition. L’objectif n’est pas de classer les pays entre leaders et retardataires, mais de comparer les logiques qui structurent les systèmes énergétiques nationaux.",
      summaryP2: "Le modèle utilise des indicateurs comparables comme la part renouvelable, le mix technologique, l’intensité énergétique et les émissions par habitant. Les totaux bruts liés à la taille des pays ont été exclus, et la séparation modérée entre les clusters est présentée comme une limite, non comme une certitude.",
      kpiGridAria: "Indicateurs de synthèse du projet",
      kpiCountries: "Pays et économies",
      kpiClusters: "Profils de transition",
      kpiRenewableShare: "Part moyenne d’électricité renouvelable",
      kpiEmissions: "Émissions moyennes par habitant",
      mapTitle: "Où chaque profil apparaît",
      mapBody: "Les profils sont mondiaux. Aucune région ne possède à elle seule un modèle de transition.",
      worldMapAria: "Carte du monde colorée selon le profil",
      clusterDistTitle: "La plupart des pays se répartissent entre deux grands profils",
      clusterDistBody: "Le profil de capacité avancée est plus restreint. Les profils hydroélectrique et solaire regroupent la majorité des pays.",
      clusterDistributionAria: "Graphique de répartition des profils",
      topRenewableTitle: "Une forte part renouvelable est souvent portée par l’hydroélectricité",
      topRenewableBody: "Les pays en tête de la part renouvelable sont surtout des systèmes hydroélectriques, avec quelques leaders à forte capacité.",
      topRenewableAria: "Pays en tête selon la part renouvelable",
      whyEyebrow: "Pourquoi ce projet",
      whyTitle: "Un classement unique masque la forme de la transition.",
      whyBody: "Un classement montre quels pays obtiennent les valeurs les plus élevées sur un indicateur. Il ne montre pas pourquoi des pays avec des parts renouvelables proches peuvent dépendre de technologies, de niveaux de demande ou de profils d’émissions différents.",
      insightBusinessTitle: "Enjeu métier",
      insightBusinessBody: "Les décideurs ont besoin d’une lecture compacte des trajectoires, sans réduire les pays à un score unique.",
      insightAnalyticalTitle: "Défi analytique",
      insightAnalyticalBody: "Part renouvelable, mix technologique, accès à l’électricité, émissions et revenu ne progressent pas tous dans le même sens.",
      insightClusteringTitle: "Pourquoi le clustering",
      insightClusteringBody: "Le clustering regroupe les pays selon leur similarité mesurée, sans variable cible et sans prévision.",
      dataEyebrow: "Les données",
      dataTitle: "Quatre sources officielles, une vue au niveau pays.",
      dataBody: "L’analyse combine des sources officielles dans une table de référence par pays. Le site lit les résultats finaux clusterisés et ne reconstruit ni ne modifie l’analyse.",
      coverageLabel: "Couverture",
      roleLabel: "Rôle",
      sourceWorldBankBody: "Métadonnées des pays, population, PIB, PIB par habitant et accès à l’électricité.",
      sourceWorldBankCoverage: "Structure pays-année et indicateurs socioéconomiques",
      sourceWorldBankRole: "Contexte de développement et contexte économique",
      sourceIrenaBody: "Capacité et production renouvelables par technologie.",
      sourceIrenaCoverage: "Solaire, éolien, hydroélectricité, bioénergie et géothermie",
      sourceIrenaRole: "Mix technologique renouvelable et rythme de transition",
      sourceEdgarBody: "Émissions de gaz à effet de serre et indicateurs d’intensité d’émissions.",
      sourceEdgarCoverage: "Émissions totales, par habitant et rapportées au PIB",
      sourceEdgarRole: "Empreinte carbone et intensité des émissions",
      sourceEiaBody: "Production d’électricité, consommation d’électricité, production et consommation d’énergie.",
      sourceEiaCoverage: "Indicateurs énergétiques internationaux annuels",
      sourceEiaRole: "Électricité, demande énergétique et sécurité énergétique",
      methodEyebrow: "Méthodologie",
      methodTitle: "Comment l’analyse transforme les données en profils.",
      methodBody: "Le processus sépare les données sources, les indicateurs construits, les entrées du modèle et les sorties de présentation. Cette séparation rend le projet plus facile à auditer et à expliquer.",
      methodTimelineAria: "Pipeline méthodologique du projet",
      stepDataAcquisition: "Acquisition des données",
      stepCleaning: "Nettoyage",
      stepIntegration: "Intégration",
      stepEda: "Analyse exploratoire",
      stepFeatureEngineering: "Construction des variables",
      stepFeatureSelection: "Sélection des variables",
      stepScaling: "Standardisation",
      stepHierarchical: "Clustering hiérarchique",
      stepKmeans: "K-Means",
      stepValidation: "Validation",
      stepBi: "Spécification BI",
      stepStorytelling: "Storytelling",
      edaEyebrow: "Analyse exploratoire",
      edaTitle: "L’analyse exploratoire a orienté le choix des variables.",
      edaBody: "L’analyse exploratoire a montré que les totaux bruts mesurent surtout la taille des pays. Le modèle utilise donc des ratios, des parts, des intensités et des indicateurs par habitant. Les valeurs atypiques ont été documentées plutôt que retirées, car certains systèmes énergétiques singuliers peuvent correspondre à de vrais profils.",
      missingTitle: "Là où la couverture est la plus fragile",
      missingBody: "Les mesures de part renouvelable et d’intensité présentent les plus grands manques. L’imputation n’intervient qu’au moment du clustering.",
      missingChartAria: "Graphique des valeurs manquantes par variable",
      correlationTitle: "Pourquoi les totaux bruts ont été évités",
      correlationBody: "Les grands agrégats des systèmes énergétiques évoluent souvent ensemble. Le modèle repose donc sur des indicateurs comparables.",
      correlationChartAria: "Graphique de corrélation",
      featuresEyebrow: "Construction des variables",
      featuresTitle: "Le modèle compare des intensités, pas des volumes.",
      featuresBody: "Le jeu de données préparé pour le clustering utilise 17 variables sélectionnées. Elles décrivent les systèmes énergétiques par rapport à la population, au PIB et au mix électrique : capacité par habitant, part renouvelable, mix technologique, demande énergétique, sécurité énergétique et émissions. La capacité par habitant et la production renouvelable par habitant ont été conservées, car le stock d’infrastructures et la production effectivement livrée sont deux signaux distincts.",
      featurePerCapitaTitle: "Par habitant",
      featurePerCapitaBody: "Capacité renouvelable, production renouvelable, électricité et demande énergétique.",
      featureSharesTitle: "Parts",
      featureSharesBody: "Part d’électricité renouvelable et parts des technologies renouvelables.",
      featureIntensityTitle: "Intensité",
      featureIntensityBody: "Capacité rapportée au PIB, intensité énergétique du PIB et intensité des émissions.",
      featureSecurityTitle: "Sécurité",
      featureSecurityBody: "Dépendance nette aux importations d’énergie comme indicateur d’exposition du système énergétique.",
      clusteringEyebrow: "Clustering",
      clusteringTitle: "Trois profils offrent le meilleur compromis entre clarté et robustesse.",
      clusteringBody: "K=2 séparait plus nettement les pays sur un indicateur, mais réduisait l’analyse à une division binaire. Les valeurs de K plus élevées créaient de très petits groupes. K=3 a été retenu comme la segmentation non binaire la plus lisible, avec StandardScaler pour rendre les indicateurs comparables sans isoler les pays atypiques dans des profils dédiés.",
      metricScaler: "Standardisation",
      metricRecommendedK: "K recommandé",
      metricSilhouette: "Silhouette",
      metricDavies: "Davies-Bouldin",
      metricCalinski: "Calinski-Harabasz",
      metricsChartTitle: "Pourquoi trois profils ont été retenus",
      metricsChartBody: "K=2 est trop grossier. Les valeurs de K plus élevées fragmentent les résultats en très petits groupes.",
      metricsChartAria: "Graphique des métriques de clustering par K",
      clusteringNote: "Les clusters doivent être lus comme des profils larges. La séparation est modérée. Les pays situés à la frontière peuvent ressembler à plusieurs groupes.",
      clustersEyebrow: "Profils issus du clustering",
      clustersTitle: "Ce qui différencie les profils.",
      clustersBody: "Chaque profil est défini par les indicateurs situés au-dessus ou au-dessous de la moyenne mondiale. Les libellés sont des raccourcis descriptifs, et non des classements ou des notes de politique publique.",
      heatmapTitle: "Les variables qui structurent chaque profil",
      heatmapBody: "Les valeurs vertes sont au-dessus de la moyenne mondiale. Les valeurs orangées sont en dessous. Comparez les profils, pas les classements.",
      heatmapAria: "Carte thermique des profils de clustering",
      explorerEyebrow: "Explorateur interactif de pays",
      explorerTitle: "Choisissez un pays, puis comparez-le à ses pairs.",
      explorerBody: "Utilisez le sélecteur pour voir comment un pays se compare à son profil et quels pairs présentent la signature d’indicateurs la plus proche.",
      explorerFiltersAria: "Filtres de l’explorateur de pays",
      countryLabel: "Pays",
      clusterLabel: "Profil",
      technologyTitle: "Ce qui structure le mix renouvelable",
      technologyBody: "Les parts de capacité montrent si le pays est davantage orienté vers le solaire, l’éolien, l’hydroélectricité ou des technologies renouvelables de plus petite taille.",
      technologyChartAria: "Graphique du mix technologique",
      countryCompareTitle: "Les écarts du pays par rapport à son profil",
      countryCompareBody: "Les valeurs indexées comparent le pays sélectionné à la moyenne du profil qui lui est attribué.",
      countryCompareAria: "Graphique de comparaison pays",
      peerChartTitle: "Les pays les plus proches",
      peerChartBody: "Plus la distance de profil est faible, plus les pays sont proches sur les indicateurs du clustering.",
      peerChartAria: "Graphique des pairs les plus proches",
      peerPanelTitle: "Pairs les plus proches dans le même profil",
      peerPanelBody: "Utilisez cette vue comme guide de similarité, pas comme classement de performance ou recommandation politique.",
      findingsEyebrow: "Principaux enseignements",
      findingsTitle: "Trois tendances se détachent.",
      findingCapacityTitle: "Les leaders en capacité forment un petit groupe à forte intensité.",
      findingCapacityBody: "Ce profil combine une forte capacité renouvelable par habitant, un développement récent important, un revenu plus élevé et une production renouvelable par habitant plus forte.",
      findingHydroTitle: "L’hydroélectricité explique de nombreuses parts renouvelables élevées.",
      findingHydroBody: "De nombreux systèmes électriques très renouvelables sont moins définis par le déploiement de nouvelles technologies que par la prépondérance de l’hydroélectricité.",
      findingSolarTitle: "Une forte orientation solaire peut précéder une forte part renouvelable.",
      findingSolarBody: "Certains pays ont une capacité renouvelable très solaire, mais affichent encore une part d’électricité renouvelable inférieure à la moyenne dans l’année d’ancrage.",
      implicationsEyebrow: "Implications métier",
      implicationsTitle: "Des profils pour poser de meilleures questions.",
      implicationsP1: "Gouvernements, investisseurs et analystes peuvent utiliser les profils pour structurer leur diagnostic : l’enjeu principal concerne-t-il la capacité, le mix technologique, l’intensité d’émissions, la demande énergétique ou le contexte économique ?",
      implicationsP2: "Le résultat n’est pas une prescription de politique publique. C’est un niveau de segmentation pour comparer les pairs et structurer une analyse plus ciblée.",
      limitationsEyebrow: "Limites",
      limitationsTitle: "Lire les résultats avec prudence.",
      limitationsBody: "Les profils résument une similarité mesurée sur une année analytique. Ils ne permettent pas d’établir une causalité, ne classent pas la qualité des politiques publiques et ne prévoient pas les progrès futurs.",
      limitAnchorTitle: "Année d’ancrage",
      limitAnchorBody: "Le clustering reflète l’année de référence analytique 2023, pas une trajectoire dynamique complète.",
      limitCoverageTitle: "Couverture",
      limitCoverageBody: "Le jeu de données couvre les pays et économies disponibles dans les sources officielles approuvées. La couverture n’est pas identique pour chaque indicateur.",
      limitMissingTitle: "Valeurs manquantes",
      limitMissingBody: "Les valeurs manquantes ont été documentées et imputées uniquement pendant le clustering pour préserver la couverture des pays, ce qui peut rapprocher les cas incomplets du profil médian.",
      limitAssumptionsTitle: "Hypothèses de clustering",
      limitAssumptionsBody: "La méthode de clustering privilégie des groupes compacts dans l’espace des variables du modèle. Les trajectoires réelles peuvent être continues plutôt que naturellement séparées.",
      limitInterpretationTitle: "Limites d’interprétation",
      limitInterpretationBody: "Les clusters sont des profils analytiques, et non des classifications officielles, des recommandations politiques, des prévisions ou des explications causales.",
      futureEyebrow: "Travaux futurs",
      futureTitle: "Des prolongements naturels.",
      futureLongitudinal: "Clustering longitudinal",
      futureRefresh: "Actualisation annuelle des données",
      futureSensitivity: "Tests de sensibilité des variables",
      futurePolicy: "Enrichissement par des indicateurs de politique publique",
      futureRegional: "Analyses régionales approfondies",
      futureCaseStudies: "Études de cas par pays",
      sourcesEyebrow: "Sources",
      sourcesTitle: "Sources officielles utilisées dans l’analyse.",
      sourcesBody: "Banque mondiale, IRENA, EDGAR et U.S. Energy Information Administration. L’image de couverture utilise les actifs visuels officiels fournis pour cette publication. Les noms des sources sont affichés comme libellés texte plutôt que comme logos officiels.",
      footerProjectKicker: "Atlas de la transition énergétique",
      footerProjectTitle: "Cartographier la transition énergétique mondiale",
      footerProjectBody: "Une analyse de data science au format éditorial, construite à partir de sources officielles, d’une construction transparente des variables et de résultats de clustering validés.",
      footerAuthorKicker: "Auteur",
      footerAuthorRole: "Data Analyst • BI Analyst • Data Scientist",
      authorLinksAria: "Liens de l’auteur",
      footerGithub: "GitHub",
      footerLinkedin: "LinkedIn",
      footerPortfolio: "Portfolio",
      footerEmail: "Email",
      githubAria: "Profil GitHub",
      linkedinAria: "Profil LinkedIn",
      portfolioAria: "Portfolio de Marcos Solon",
      emailAria: "Email de Marcos Solon",
      footerMetadataKicker: "Métadonnées de publication",
      datasetVersionLabel: "Version des données",
      datasetVersionValue: "Année de référence analytique 2023",
      methodologyVersionLabel: "Version méthodologique",
      methodologyVersionValue: "Pipeline de clustering audité, v1.0",
      lastUpdateLabel: "Dernière mise à jour",
      lastUpdateValue: "2 juillet 2026",
      footerCopyright: "© 2026 Marcos Solon. Publié sous la forme d’une analyse professionnelle de data science.",
      footerReferenceAria: "Liens de référence du pied de page",
      footerSources: "Sources de données",
      footerMethodology: "Méthodologie",
      footerLimitations: "Limites",
      countrySingular: "pays",
      countryPlural: "pays",
      sampleLabel: "de l’échantillon",
      allClusters: "Tous les profils",
      selectedCountry: "Pays sélectionné",
      renewableShare: "Part renouvelable",
      gdpPerCapita: "PIB par habitant",
      emissionsPerCapita: "Émissions par habitant",
      electricityPerCapita: "Électricité par habitant",
      clusterAverage: "Moyenne du profil",
      indexedScore: "Score indexé (0-100)",
      candidateK: "K candidat",
      profileDistance: "Distance de profil",
      profileDistanceStandardized: "Distance de profil (standardisée)",
      region: "Région",
      incomeGroup: "Groupe de revenu",
      missing: "Valeurs manquantes",
      whatToNotice: "À observer :",
      watchpoint: "Point d’attention :",
      representativeCountries: "Pays représentatifs :",
      notAvailable: "n/d",
      plotlyFallback: "Plotly n’a pas pu être chargé. Vérifiez que plotly/plotly.min.js existe.",
      dataErrorPrefix: "La structure du site est chargée, mais les données des graphiques n’ont pas pu être chargées :",
      dataErrorSuffix: "Exécutez le site avec un serveur HTTP local plutôt qu’en ouvrant le fichier directement.",
      featureLabels: {
        access_to_electricity_pct: "Accès à l’électricité",
        gdp_per_capita_constant_2015_usd: "PIB par habitant",
        renewable_capacity_per_million_people_mw: "Capacité renouvelable / M hab.",
        renewable_capacity_per_billion_gdp_mw: "Capacité renouvelable / PIB",
        renewable_capacity_gw: "Capacité renouvelable",
        renewable_generation_per_capita_kwh: "Production renouvelable / habitant",
        renewable_generation_gwh: "Production renouvelable",
        renewable_electricity_share_pct: "Part d’électricité renouvelable",
        electricity_net_consumption_twh: "Consommation électrique nette",
        electricity_net_generation_twh: "Production électrique nette",
        solar_share_of_renewable_capacity_pct: "Part solaire",
        solar_capacity_gw: "Capacité solaire",
        solar_generation_gwh: "Production solaire",
        wind_share_of_renewable_capacity_pct: "Part éolienne",
        wind_capacity_gw: "Capacité éolienne",
        wind_generation_gwh: "Production éolienne",
        hydropower_share_of_renewable_capacity_pct: "Part hydroélectrique",
        hydropower_capacity_gw: "Capacité hydroélectrique",
        hydropower_generation_gwh: "Production hydroélectrique",
        bioenergy_geothermal_share_of_renewable_capacity_pct: "Bioénergie + géothermie",
        geothermal_capacity_gw: "Capacité géothermique",
        geothermal_generation_gwh: "Production géothermique",
        renewable_capacity_additions_2018_2023_mw_per_million_people: "Ajouts 2018-2023",
        electricity_consumption_per_capita_kwh: "Conso. électrique / hab.",
        total_energy_consumption_per_capita_gj: "Conso. d’énergie / hab.",
        total_energy_consumption_pj: "Consommation totale d’énergie",
        total_energy_intensity_of_gdp_mj_per_usd: "Intensité énergétique du PIB",
        net_energy_import_dependency_pct: "Dépendance nette aux importations",
        ghg_total_mt_co2eq: "Émissions totales de GES",
        ghg_per_capita_t_co2eq_per_capita: "Émissions / habitant",
        ghg_per_gdp_t_co2eq_per_kusd: "Émissions / PIB"
      },
      clusterNames: {
        1: "Leaders avancés en capacité renouvelable",
        2: "Systèmes hydroélectriques renouvelables",
        3: "Systèmes solaires à faible part renouvelable"
      },
      clusterShortNames: {
        1: "Leaders de capacité",
        2: "Hydro-renouvelable",
        3: "Orientation solaire"
      },
      clusterDescriptions: {
        1: "Un petit profil caractérisé par une forte capacité renouvelable par habitant, un déploiement récent important et un PIB par habitant plus élevé.",
        2: "Un profil large où l’hydroélectricité porte une grande partie du signal d’électricité renouvelable.",
        3: "Le profil le plus nombreux, marqué par des mix de capacité très orientés solaire et une part d’électricité renouvelable plus faible en 2023."
      },
      clusterStrengths: {
        1: "Forte intensité d’infrastructure renouvelable et production renouvelable livrée par habitant.",
        2: "Part d’électricité renouvelable supérieure à la moyenne, soutenue par une capacité dominée par l’hydroélectricité.",
        3: "Orientation solaire nette dans un groupe large et géographiquement mixte."
      },
      clusterChallenges: {
        1: "C’est le profil le plus petit et le moins séparé. Les pays en frontière doivent être interprétés avec prudence.",
        2: "De nombreux pays de ce profil ont un PIB par habitant et une consommation d’électricité par habitant plus faibles.",
        3: "La part de capacité solaire ne s’est pas encore traduite par une part d’électricité renouvelable supérieure à la moyenne."
      },
      technologyLabels: {
        solar: "Solaire",
        wind: "Éolien",
        hydro: "Hydroélectricité",
        bioGeo: "Bio + géothermie"
      },
      comparisonMetrics: {
        renewableShare: "Part renouvelable",
        renewableCapacity: "Capacité renouvelable",
        emissions: "Émissions",
        gdpPerCapita: "PIB par habitant"
      },
      regionLabels: {
        "East Asia & Pacific": "Asie de l’Est et Pacifique",
        "Europe & Central Asia": "Europe et Asie centrale",
        "Latin America & Caribbean": "Amérique latine et Caraïbes",
        "Middle East, North Africa, Afghanistan & Pakistan": "Moyen-Orient, Afrique du Nord, Afghanistan et Pakistan",
        "North America": "Amérique du Nord",
        "South Asia": "Asie du Sud",
        "Sub-Saharan Africa": "Afrique subsaharienne"
      },
      incomeLabels: {
        "High income": "Revenu élevé",
        "Low income": "Faible revenu",
        "Lower middle income": "Revenu intermédiaire inférieur",
        "Not classified": "Non classé",
        "Upper middle income": "Revenu intermédiaire supérieur"
      }
    },
    pt: {
      htmlLang: "pt-BR",
      locale: "pt-BR",
      ogLocale: "pt_BR",
      pageTitle: "Mapeando a Transição Energética Global",
      metaDescription: "Uma análise de clusterização sobre energias renováveis, sistemas elétricos, emissões e desenvolvimento econômico.",
      skipLink: "Ir para o conteúdo",
      primaryNavigationAria: "Navegação principal",
      homeAria: "Voltar ao início de Mapeando a Transição Energética Global",
      languageSelectorAria: "Seletor de idioma",
      chapterNavigationAria: "Navegação por capítulos",
      brandName: "Atlas da Transição Energética",
      headerMeta: "Guia de ciência de dados",
      countryExplorer: "Explorador de países",
      menu: "Menu",
      navBrief: "Resumo",
      navContext: "Contexto",
      navData: "Dados",
      navMethod: "Método",
      navModel: "Modelo",
      navProfiles: "Perfis",
      navExplorer: "Explorar",
      navInsights: "Achados",
      navLimits: "Limites",
      navSources: "Fontes",
      status: "Interface alterada para português.",
      heroEyebrow: "Perfis globais de transição energética",
      heroTitle: "Mapeando a Transição Energética Global",
      heroAuthorAria: "Autor do projeto",
      heroByline: "Por Marcos Solon",
      heroAuthorRole: "Data Analyst • BI Analyst • Data Scientist",
      heroSubtitle: "Análise por perfis de energias renováveis, sistemas elétricos, emissões e desenvolvimento econômico",
      heroIntro: "Explore como 217 países e economias se distribuem em perfis de transição energética estruturados por renováveis, sistemas elétricos, emissões e contexto econômico.",
      ctaRead: "Ler a análise",
      ctaExplore: "Explorar países",
      summaryEyebrow: "Resumo executivo",
      summaryTitle: "A transição energética não é uma corrida única.",
      summaryP1: "Este projeto agrupa 217 países e economias em três perfis de transição. O objetivo não é classificar países entre líderes e retardatários, mas comparar os padrões que estruturam os sistemas energéticos nacionais.",
      summaryP2: "O modelo usa indicadores comparáveis, como participação de renováveis, mix tecnológico, intensidade energética e emissões por habitante. Totais absolutos ligados ao tamanho dos países foram excluídos, e a separação moderada entre os agrupamentos é tratada como limitação, não como certeza.",
      kpiGridAria: "Indicadores resumidos do projeto",
      kpiCountries: "Países e economias",
      kpiClusters: "Perfis de transição",
      kpiRenewableShare: "Participação renovável média na eletricidade",
      kpiEmissions: "Emissões médias por habitante",
      mapTitle: "Onde cada perfil aparece",
      mapBody: "Os perfis são globais. Nenhuma região concentra sozinha um padrão de transição.",
      worldMapAria: "Mapa-múndi colorido por perfil",
      clusterDistTitle: "A maioria dos países se distribui entre dois grandes perfis",
      clusterDistBody: "O perfil de capacidade avançada é menor. Os perfis hidrelétrico e solar concentram a maior parte dos países.",
      clusterDistributionAria: "Gráfico de distribuição dos perfis",
      topRenewableTitle: "Alta participação de renováveis costuma estar ligada à hidreletricidade",
      topRenewableBody: "Os países com maior participação de renováveis são sobretudo sistemas hidrelétricos, com alguns líderes de alta capacidade.",
      topRenewableAria: "Principais países por participação de renováveis",
      whyEyebrow: "Por que este projeto",
      whyTitle: "Uma classificação única não captura a forma da transição.",
      whyBody: "Uma classificação mostra quais países têm os valores mais altos em um indicador. Ela não mostra por que países com participações renováveis parecidas podem depender de tecnologias, níveis de demanda ou perfis de emissões diferentes.",
      insightBusinessTitle: "Questão de negócio",
      insightBusinessBody: "Tomadores de decisão precisam de uma leitura compacta dos padrões de transição, sem reduzir países a uma única pontuação.",
      insightAnalyticalTitle: "Desafio analítico",
      insightAnalyticalBody: "Participação de renováveis, mix tecnológico, acesso à eletricidade, emissões e renda não evoluem todos na mesma direção.",
      insightClusteringTitle: "Por que clusterização",
      insightClusteringBody: "A clusterização agrupa países por similaridade medida, sem exigir uma variável-alvo nem fazer previsões.",
      dataEyebrow: "Os dados",
      dataTitle: "Quatro fontes oficiais, uma visão em nível de país.",
      dataBody: "A análise combina bases oficiais em uma tabela validada por país. O site lê os resultados finais da clusterização e não reconstrói nem altera a análise.",
      coverageLabel: "Cobertura",
      roleLabel: "Papel",
      sourceWorldBankBody: "Metadados dos países, população, PIB, PIB per capita e acesso à eletricidade.",
      sourceWorldBankCoverage: "Estrutura país-ano e indicadores socioeconômicos",
      sourceWorldBankRole: "Contexto de desenvolvimento e econômico",
      sourceIrenaBody: "Capacidade e geração renovável por tecnologia.",
      sourceIrenaCoverage: "Solar, eólica, hidrelétrica, bioenergia e geotérmica",
      sourceIrenaRole: "Mix tecnológico renovável e ritmo da transição",
      sourceEdgarBody: "Emissões de gases de efeito estufa e indicadores de intensidade de emissões.",
      sourceEdgarCoverage: "Emissões totais, por habitante e por intensidade do PIB",
      sourceEdgarRole: "Pegada de carbono e intensidade das emissões",
      sourceEiaBody: "Geração de eletricidade, consumo de eletricidade, produção e consumo de energia.",
      sourceEiaCoverage: "Indicadores internacionais anuais de energia",
      sourceEiaRole: "Eletricidade, demanda energética e segurança energética",
      methodEyebrow: "Metodologia",
      methodTitle: "Como a análise transforma dados em perfis.",
      methodBody: "O processo separa dados-fonte, indicadores construídos, entradas do modelo e saídas de apresentação. Essa separação torna o projeto mais fácil de auditar e explicar.",
      methodTimelineAria: "Etapas metodológicas do projeto",
      stepDataAcquisition: "Aquisição de dados",
      stepCleaning: "Limpeza",
      stepIntegration: "Integração",
      stepEda: "Análise exploratória",
      stepFeatureEngineering: "Construção de variáveis",
      stepFeatureSelection: "Seleção de variáveis",
      stepScaling: "Padronização",
      stepHierarchical: "Clusterização hierárquica",
      stepKmeans: "K-Means",
      stepValidation: "Validação",
      stepBi: "Especificação BI",
      stepStorytelling: "Narrativa de dados",
      edaEyebrow: "Análise exploratória",
      edaTitle: "A análise exploratória orientou a escolha das variáveis.",
      edaBody: "A análise exploratória mostrou que totais absolutos medem principalmente o tamanho dos países. Por isso, o modelo usa razões, participações, intensidades e indicadores por habitante. Valores atípicos foram documentados em vez de removidos, porque sistemas energéticos incomuns podem representar perfis reais.",
      missingTitle: "Onde a cobertura é mais frágil",
      missingBody: "Medidas de participação de renováveis e intensidade têm as maiores lacunas. A imputação ocorre somente na etapa de clusterização.",
      missingChartAria: "Gráfico de valores ausentes por variável",
      correlationTitle: "Por que os totais brutos foram evitados",
      correlationBody: "Grandes agregados dos sistemas energéticos tendem a variar juntos. Por isso, o modelo se apoia em indicadores comparáveis.",
      correlationChartAria: "Gráfico de correlação",
      featuresEyebrow: "Construção de variáveis",
      featuresTitle: "O modelo compara intensidades, não volumes.",
      featuresBody: "O conjunto de dados preparado para clusterização usa 17 variáveis selecionadas. Elas descrevem os sistemas energéticos em relação à população, ao PIB e ao mix elétrico: capacidade por habitante, participação de renováveis, mix tecnológico, demanda energética, segurança energética e emissões. Capacidade por habitante e geração renovável por habitante foram mantidas porque estoque de infraestrutura e geração efetiva são sinais diferentes.",
      featurePerCapitaTitle: "Por habitante",
      featurePerCapitaBody: "Capacidade renovável, geração renovável, consumo de eletricidade e demanda energética.",
      featureSharesTitle: "Participações",
      featureSharesBody: "Participação renovável na eletricidade e participação das tecnologias renováveis.",
      featureIntensityTitle: "Intensidade",
      featureIntensityBody: "Capacidade por PIB, intensidade energética do PIB e intensidade de emissões.",
      featureSecurityTitle: "Segurança energética",
      featureSecurityBody: "Dependência líquida de importações de energia como indicador de exposição do sistema energético.",
      clusteringEyebrow: "Clusterização",
      clusteringTitle: "Três perfis equilibram clareza e robustez.",
      clusteringBody: "K=2 separava os países com mais clareza em um indicador, mas reduzia a análise a uma divisão binária. Valores maiores de K criavam grupos muito pequenos. K=3 foi escolhido como a segmentação não binária mais legível, usando StandardScaler para manter os indicadores comparáveis sem isolar países com valores atípicos em perfis próprios.",
      metricScaler: "Padronização",
      metricRecommendedK: "K recomendado",
      metricSilhouette: "Silhouette",
      metricDavies: "Davies-Bouldin",
      metricCalinski: "Calinski-Harabasz",
      metricsChartTitle: "Por que três perfis foram selecionados",
      metricsChartBody: "K=2 é amplo demais. Valores maiores de K fragmentam os resultados em grupos muito pequenos.",
      metricsChartAria: "Gráfico de métricas de clusterização por K",
      clusteringNote: "Os perfis devem ser lidos como agrupamentos amplos. A separação é moderada, então países na fronteira podem se parecer com mais de um grupo.",
      clustersEyebrow: "Perfis da clusterização",
      clustersTitle: "O que diferencia os perfis.",
      clustersBody: "Cada perfil é definido pelos indicadores acima ou abaixo da média global. Os rótulos são atalhos descritivos, não classificações nem notas de política pública.",
      heatmapTitle: "Quais variáveis estruturam cada perfil",
      heatmapBody: "Valores verdes estão acima da média global. Valores laranja estão abaixo. Compare perfis, não classificações.",
      heatmapAria: "Mapa de calor dos perfis da clusterização",
      explorerEyebrow: "Explorador interativo de países",
      explorerTitle: "Comece por um país e encontre pares comparáveis.",
      explorerBody: "Use o seletor para ver como um país se compara ao seu perfil e quais pares apresentam a assinatura de indicadores mais parecida.",
      explorerFiltersAria: "Filtros do explorador de países",
      countryLabel: "País",
      clusterLabel: "Perfil",
      technologyTitle: "O que estrutura o mix renovável",
      technologyBody: "As participações de capacidade mostram se o país é mais orientado para solar, eólica, hidrelétrica ou tecnologias renováveis de menor escala.",
      technologyChartAria: "Gráfico do mix tecnológico",
      countryCompareTitle: "Diferenças do país em relação ao seu perfil",
      countryCompareBody: "Valores indexados comparam o país selecionado com a média do perfil ao qual ele foi atribuído.",
      countryCompareAria: "Gráfico de comparação do país",
      peerChartTitle: "Países mais semelhantes",
      peerChartBody: "Quanto menor a distância de perfil, mais próximos os países estão nos indicadores da clusterização.",
      peerChartAria: "Gráfico dos pares mais próximos",
      peerPanelTitle: "Pares mais próximos dentro do mesmo perfil",
      peerPanelBody: "Use esta visualização como guia de similaridade, não como classificação de desempenho ou recomendação de política pública.",
      findingsEyebrow: "Principais achados",
      findingsTitle: "Três padrões se destacam.",
      findingCapacityTitle: "Líderes em capacidade formam um grupo pequeno e de alta intensidade.",
      findingCapacityBody: "Este perfil combina alta capacidade renovável por habitante, forte expansão recente, renda mais elevada e maior geração renovável por habitante.",
      findingHydroTitle: "A hidreletricidade explica muitas participações renováveis elevadas.",
      findingHydroBody: "Muitos sistemas elétricos altamente renováveis são definidos menos pelo avanço de novas tecnologias e mais pela predominância hidrelétrica.",
      findingSolarTitle: "Forte orientação solar pode anteceder alta participação renovável.",
      findingSolarBody: "Alguns países têm capacidade renovável muito orientada para energia solar, mas ainda mostram participação renovável na eletricidade abaixo da média no ano de referência.",
      implicationsEyebrow: "Implicações para a decisão",
      implicationsTitle: "Use os perfis para fazer perguntas melhores.",
      implicationsP1: "Governos, investidores e analistas podem usar os perfis para estruturar o diagnóstico: a principal questão está na capacidade, no mix tecnológico, na intensidade de emissões, na demanda energética ou no contexto econômico?",
      implicationsP2: "O resultado não é uma prescrição de política pública. É uma camada de segmentação para comparar pares e estruturar análises mais direcionadas.",
      limitationsEyebrow: "Limitações",
      limitationsTitle: "Leia os resultados com cautela.",
      limitationsBody: "Os perfis resumem similaridade medida em um ano analítico. Eles não permitem inferir causalidade, não classificam a qualidade das políticas públicas e não preveem progresso futuro.",
      limitAnchorTitle: "Ano de referência",
      limitAnchorBody: "A clusterização reflete o ano de referência analítico de 2023, não uma trajetória dinâmica completa.",
      limitCoverageTitle: "Cobertura",
      limitCoverageBody: "O conjunto de dados cobre países e economias disponíveis nas fontes oficiais aprovadas. A cobertura não é idêntica para todos os indicadores.",
      limitMissingTitle: "Valores ausentes",
      limitMissingBody: "Valores ausentes foram documentados e imputados apenas durante a clusterização para preservar a cobertura dos países, o que pode aproximar casos incompletos do perfil mediano.",
      limitAssumptionsTitle: "Hipóteses da clusterização",
      limitAssumptionsBody: "O método de clusterização favorece grupos compactos no espaço de variáveis do modelo. Trajetórias reais podem ser contínuas em vez de naturalmente separadas.",
      limitInterpretationTitle: "Limites de interpretação",
      limitInterpretationBody: "Os agrupamentos são perfis analíticos, e não classificações oficiais, recomendações de política pública, previsões ou explicações causais.",
      futureEyebrow: "Trabalhos futuros",
      futureTitle: "Próximos desdobramentos naturais.",
      futureLongitudinal: "Clusterização longitudinal",
      futureRefresh: "Atualização anual dos dados",
      futureSensitivity: "Testes de sensibilidade das variáveis",
      futurePolicy: "Enriquecimento com indicadores de política pública",
      futureRegional: "Análises regionais aprofundadas",
      futureCaseStudies: "Estudos de caso por país",
      sourcesEyebrow: "Fontes",
      sourcesTitle: "Fontes oficiais utilizadas na análise.",
      sourcesBody: "Banco Mundial, IRENA, EDGAR e U.S. Energy Information Administration. A imagem de capa usa os ativos visuais oficiais fornecidos para esta publicação. Os nomes das fontes são apresentados como rótulos de texto, não como logotipos oficiais.",
      footerProjectKicker: "Atlas da Transição Energética",
      footerProjectTitle: "Mapeando a Transição Energética Global",
      footerProjectBody: "Uma análise de ciência de dados em formato editorial, construída com fontes oficiais, construção transparente de variáveis e resultados de clusterização validados.",
      footerAuthorKicker: "Autor",
      footerAuthorRole: "Data Analyst • BI Analyst • Data Scientist",
      authorLinksAria: "Links do autor",
      footerGithub: "GitHub",
      footerLinkedin: "LinkedIn",
      footerPortfolio: "Portfólio",
      footerEmail: "E-mail",
      githubAria: "Perfil no GitHub",
      linkedinAria: "Perfil no LinkedIn",
      portfolioAria: "Portfólio de Marcos Solon",
      emailAria: "E-mail de Marcos Solon",
      footerMetadataKicker: "Metadados da publicação",
      datasetVersionLabel: "Versão dos dados",
      datasetVersionValue: "Ano de referência analítico 2023",
      methodologyVersionLabel: "Versão da metodologia",
      methodologyVersionValue: "Processo de clusterização auditado, v1.0",
      lastUpdateLabel: "Última atualização",
      lastUpdateValue: "2 de julho de 2026",
      footerCopyright: "© 2026 Marcos Solon. Publicado como uma análise profissional de ciência de dados.",
      footerReferenceAria: "Links de referência do rodapé",
      footerSources: "Fontes de dados",
      footerMethodology: "Metodologia",
      footerLimitations: "Limitações",
      countrySingular: "país",
      countryPlural: "países",
      sampleLabel: "da amostra",
      allClusters: "Todos os perfis",
      selectedCountry: "País selecionado",
      renewableShare: "Participação de renováveis",
      gdpPerCapita: "PIB per capita",
      emissionsPerCapita: "Emissões por habitante",
      electricityPerCapita: "Eletricidade por habitante",
      clusterAverage: "Média do perfil",
      indexedScore: "Índice (0-100)",
      candidateK: "K candidato",
      profileDistance: "Distância de perfil",
      profileDistanceStandardized: "Distância de perfil (padronizada)",
      region: "Região",
      incomeGroup: "Grupo de renda",
      missing: "Valores ausentes",
      whatToNotice: "O que observar:",
      watchpoint: "Ponto de atenção:",
      representativeCountries: "Países representativos:",
      notAvailable: "n/d",
      plotlyFallback: "Não foi possível carregar o Plotly. Confirme se plotly/plotly.min.js existe.",
      dataErrorPrefix: "A estrutura do site foi carregada, mas os dados dos gráficos não puderam ser carregados:",
      dataErrorSuffix: "Execute o site por um servidor HTTP local em vez de abrir o arquivo diretamente.",
      featureLabels: {
        access_to_electricity_pct: "Acesso à eletricidade",
        gdp_per_capita_constant_2015_usd: "PIB per capita",
        renewable_capacity_per_million_people_mw: "Capacidade renovável / mi hab.",
        renewable_capacity_per_billion_gdp_mw: "Capacidade renovável / PIB",
        renewable_capacity_gw: "Capacidade renovável",
        renewable_generation_per_capita_kwh: "Geração renovável / hab.",
        renewable_generation_gwh: "Geração renovável",
        renewable_electricity_share_pct: "Participação renovável na eletricidade",
        electricity_net_consumption_twh: "Consumo elétrico líquido",
        electricity_net_generation_twh: "Geração elétrica líquida",
        solar_share_of_renewable_capacity_pct: "Participação solar",
        solar_capacity_gw: "Capacidade solar",
        solar_generation_gwh: "Geração solar",
        wind_share_of_renewable_capacity_pct: "Participação eólica",
        wind_capacity_gw: "Capacidade eólica",
        wind_generation_gwh: "Geração eólica",
        hydropower_share_of_renewable_capacity_pct: "Participação hidrelétrica",
        hydropower_capacity_gw: "Capacidade hidrelétrica",
        hydropower_generation_gwh: "Geração hidrelétrica",
        bioenergy_geothermal_share_of_renewable_capacity_pct: "Bioenergia + geotérmica",
        geothermal_capacity_gw: "Capacidade geotérmica",
        geothermal_generation_gwh: "Geração geotérmica",
        renewable_capacity_additions_2018_2023_mw_per_million_people: "Adições 2018-2023",
        electricity_consumption_per_capita_kwh: "Consumo elétrico / hab.",
        total_energy_consumption_per_capita_gj: "Consumo de energia / hab.",
        total_energy_consumption_pj: "Consumo total de energia",
        total_energy_intensity_of_gdp_mj_per_usd: "Intensidade energética do PIB",
        net_energy_import_dependency_pct: "Dependência líquida de importações",
        ghg_total_mt_co2eq: "Emissões totais de GEE",
        ghg_per_capita_t_co2eq_per_capita: "Emissões / hab.",
        ghg_per_gdp_t_co2eq_per_kusd: "Emissões / PIB"
      },
      clusterNames: {
        1: "Líderes avançados em capacidade renovável",
        2: "Sistemas hidrelétricos renováveis",
        3: "Sistemas solares com baixa participação renovável"
      },
      clusterShortNames: {
        1: "Líderes de capacidade",
        2: "Hidro-renovável",
        3: "Orientação solar"
      },
      clusterDescriptions: {
        1: "Um perfil pequeno, caracterizado por alta capacidade renovável por habitante, forte expansão recente e PIB per capita mais elevado.",
        2: "Um perfil amplo em que a hidreletricidade concentra boa parte do sinal de participação renovável na eletricidade.",
        3: "O perfil mais numeroso, marcado por composições de capacidade muito orientadas para energia solar e menor participação renovável na eletricidade no ano de referência de 2023."
      },
      clusterStrengths: {
        1: "Alta intensidade de infraestrutura renovável e geração renovável entregue por habitante.",
        2: "Participação renovável na eletricidade acima da média, sustentada por capacidade fortemente hidrelétrica.",
        3: "Orientação solar clara em um grupo amplo e geograficamente misto."
      },
      clusterChallenges: {
        1: "Este é o menor e menos separado dos perfis. Países próximos às fronteiras dos grupos exigem interpretação cuidadosa.",
        2: "Muitos países neste perfil têm PIB per capita e consumo de eletricidade por habitante mais baixos.",
        3: "A participação da capacidade solar ainda não se traduziu em participação renovável na eletricidade acima da média."
      },
      technologyLabels: {
        solar: "Solar",
        wind: "Eólica",
        hydro: "Hidrelétrica",
        bioGeo: "Bio + geotermia"
      },
      comparisonMetrics: {
        renewableShare: "Participação de renováveis",
        renewableCapacity: "Capacidade renovável",
        emissions: "Emissões",
        gdpPerCapita: "PIB per capita"
      },
      regionLabels: {
        "East Asia & Pacific": "Leste Asiático e Pacífico",
        "Europe & Central Asia": "Europa e Ásia Central",
        "Latin America & Caribbean": "América Latina e Caribe",
        "Middle East, North Africa, Afghanistan & Pakistan": "Oriente Médio, Norte da África, Afeganistão e Paquistão",
        "North America": "América do Norte",
        "South Asia": "Sul da Ásia",
        "Sub-Saharan Africa": "África Subsaariana"
      },
      incomeLabels: {
        "High income": "Alta renda",
        "Low income": "Baixa renda",
        "Lower middle income": "Renda média-baixa",
        "Not classified": "Não classificado",
        "Upper middle income": "Renda média-alta"
      }
    }
  };

  let currentLanguage = "en";
  let appState = null;
  let explorerApi = null;

  document.addEventListener("DOMContentLoaded", init);

  async function init() {
    setupNavigation();
    setupFooterLinks();
    setupLanguageSwitcher();
    setupReveal();

    if (!window.Plotly) {
      showPlotlyFallback();
      return;
    }

    try {
      const [clustered, clusterSummary, clusterMetrics, clusterProfiles, missing, correlations] =
        await Promise.all([
          loadCsv(DATA_PATHS.clustered),
          loadCsv(DATA_PATHS.clusterSummary),
          loadCsv(DATA_PATHS.clusterMetrics),
          loadCsv(DATA_PATHS.clusterProfiles),
          loadCsv(DATA_PATHS.missing),
          loadCsv(DATA_PATHS.correlations)
        ]);

      appState = {
        clustered,
        clusterSummary,
        clusterMetrics,
        clusterProfiles,
        missing,
        correlations
      };

      renderLocalizedData();
      explorerApi = setupExplorer(appState);
      setupResponsivePlots();
    } catch (error) {
      console.error(error);
      showDataError(error);
    }
  }

  function parseCsv(text) {
    const rows = [];
    let field = "";
    let row = [];
    let quoted = false;

    for (let i = 0; i < text.length; i += 1) {
      const char = text[i];
      const next = text[i + 1];

      if (quoted) {
        if (char === '"' && next === '"') {
          field += '"';
          i += 1;
        } else if (char === '"') {
          quoted = false;
        } else {
          field += char;
        }
        continue;
      }

      if (char === '"') {
        quoted = true;
      } else if (char === ",") {
        row.push(field);
        field = "";
      } else if (char === "\n") {
        row.push(field);
        rows.push(row);
        row = [];
        field = "";
      } else if (char !== "\r") {
        field += char;
      }
    }

    if (field || row.length) {
      row.push(field);
      rows.push(row);
    }

    const headers = rows.shift() || [];
    return rows
      .filter((r) => r.some((cell) => cell !== ""))
      .map((r) => {
        const item = {};
        headers.forEach((header, index) => {
          const value = r[index] ?? "";
          const numeric = Number(value);
          item[header] = value !== "" && Number.isFinite(numeric) ? numeric : value;
        });
        return item;
      });
  }

  async function loadCsv(path) {
    const response = await fetch(path);
    if (!response.ok) {
      throw new Error(`Could not load ${path}`);
    }
    return parseCsv(await response.text());
  }

  function renderLocalizedData() {
    if (!appState) return;
    renderKpis(appState.clustered);
    renderOverview(appState);
    renderEda(appState);
    renderClustering(appState);
    renderClusterProfiles(appState);
    if (explorerApi) explorerApi.refresh();
  }

  function renderKpis(data) {
    setKpi("countries", data.length);
    setKpi("clusters", new Set(data.map((d) => d.cluster_id)).size);
    setKpi("renewableShare", `${formatAverage(data, "renewable_electricity_share_pct", 1)}%`);
    setKpi("emissions", `${formatAverage(data, "ghg_per_capita_t_co2eq_per_capita", 1)} t`);
  }

  function setKpi(key, value) {
    const element = document.querySelector(`[data-kpi="${key}"]`);
    if (element) element.textContent = value;
  }

  function renderOverview(state) {
    renderWorldMap(state.clustered);
    renderClusterDistribution(state.clusterSummary);
    renderTopRenewableCountries(state.clustered);
  }

  function renderWorldMap(data) {
    const trace = {
      type: "choropleth",
      locations: data.map((d) => d.iso3),
      z: data.map((d) => d.cluster_id),
      text: data.map(displayCountry),
      customdata: data.map((d) => [
        clusterName(d),
        formatPercent(d.renewable_electricity_share_pct),
        formatNumber(d.ghg_per_capita_t_co2eq_per_capita, 1),
        formatMoney(d.gdp_per_capita_constant_2015_usd)
      ]),
      colorscale: [
        [0, COLORS.clusters[1]],
        [0.49, COLORS.clusters[1]],
        [0.5, COLORS.clusters[2]],
        [0.74, COLORS.clusters[2]],
        [0.75, COLORS.clusters[3]],
        [1, COLORS.clusters[3]]
      ],
      showscale: false,
      marker: {
        line: { color: "rgba(255,255,255,0.82)", width: 0.35 }
      },
      hovertemplate:
        `<b>%{text}</b><br>${tr("clusterLabel")}: %{customdata[0]}<br>` +
        `${tr("renewableShare")}: %{customdata[1]}<br>` +
        `${tr("emissionsPerCapita")}: %{customdata[2]} t CO2e<br>` +
        `${tr("gdpPerCapita")}: %{customdata[3]}<extra></extra>`
    };

    Plotly.react("world-map", [trace], baseLayout({
      geo: {
        projection: { type: "natural earth" },
        showframe: false,
        showcoastlines: false,
        bgcolor: "rgba(0,0,0,0)",
        landcolor: "#E1E7EA",
        countrycolor: "rgba(255,255,255,0.9)"
      },
      margin: { l: 0, r: 0, t: 0, b: 0 }
    }), config());
  }

  function renderClusterDistribution(summary) {
    const sorted = [...summary].sort((a, b) => b.country_count - a.country_count);
    const trace = {
      type: "bar",
      orientation: "h",
      y: sorted.map(clusterShortName),
      x: sorted.map((d) => d.country_count),
      customdata: sorted.map((d) => [clusterName(d), formatNumber(d.share_of_countries_pct, 1)]),
      marker: { color: sorted.map((d) => COLORS.clusters[d.cluster_id]) },
      text: sorted.map((d) => `${d.country_count} ${countryWord(d.country_count)}`),
      textposition: "outside",
      textfont: { color: "#0A111C", size: 12 },
      cliponaxis: false,
      constraintext: "none",
      hovertemplate:
        `<b>%{customdata[0]}</b><br>%{x} ${tr("countryPlural")}<br>` +
        `%{customdata[1]}% ${tr("sampleLabel")}<extra></extra>`
    };
    Plotly.react("cluster-distribution", [trace], baseLayout({
      margin: { l: 132, r: 104, t: 8, b: 34 },
      xaxis: { title: "", range: [0, Math.max(...sorted.map((d) => d.country_count)) * 1.45] },
      yaxis: { title: "" }
    }), config());
  }

  function renderTopRenewableCountries(data) {
    const top = [...data]
      .filter((d) => isFiniteNumber(d.renewable_electricity_share_pct))
      .sort((a, b) => b.renewable_electricity_share_pct - a.renewable_electricity_share_pct)
      .slice(0, 12)
      .reverse();

    const trace = {
      type: "bar",
      orientation: "h",
      y: top.map(displayCountry),
      x: top.map((d) => d.renewable_electricity_share_pct),
      marker: { color: top.map((d) => COLORS.clusters[d.cluster_id]) },
      hovertemplate: `<b>%{y}</b><br>${tr("renewableShare")}: %{x:.1f}%<extra></extra>`
    };

    Plotly.react("top-renewable-chart", [trace], baseLayout({
      margin: { l: 126, r: 20, t: 8, b: 38 },
      xaxis: { ticksuffix: "%", range: [0, 105] }
    }), config());
  }

  function renderEda(state) {
    const missing = [...state.missing]
      .sort((a, b) => b.missing_pct - a.missing_pct)
      .slice(0, 10)
      .reverse();

    Plotly.react("missing-chart", [{
      type: "bar",
      orientation: "h",
      x: missing.map((d) => d.missing_pct),
      y: missing.map((d) => labelFeature(d.feature_name)),
      marker: { color: COLORS.green },
      hovertemplate: `<b>%{y}</b><br>${tr("missing")}: %{x:.1f}%<extra></extra>`
    }], baseLayout({
      margin: { l: 236, r: 24, t: 8, b: 38 },
      xaxis: { ticksuffix: "%" }
    }), config());

    const corr = [...state.correlations].slice(0, 10).reverse();
    Plotly.react("correlation-chart", [{
      type: "bar",
      orientation: "h",
      x: corr.map((d) => Math.abs(d.pearson_correlation)),
      y: corr.map((d) => labelFeaturePair(d.variable_1, d.variable_2)),
      marker: { color: COLORS.blue },
      hovertemplate: "<b>%{y}</b><br>|Pearson|: %{x:.3f}<extra></extra>"
    }], baseLayout({
      margin: { l: 280, r: 24, t: 8, b: 38 },
      xaxis: { range: [0.9, 1] }
    }), config());
  }

  function renderClustering(state) {
    const metrics = state.clusterMetrics;
    Plotly.react("metrics-chart", [
      {
        type: "scatter",
        mode: "lines+markers",
        name: tr("metricSilhouette"),
        x: metrics.map((d) => d.k),
        y: metrics.map((d) => d.silhouette_score),
        line: { color: COLORS.green, width: 3 },
        marker: { size: 7 }
      },
      {
        type: "scatter",
        mode: "lines+markers",
        name: tr("metricDavies"),
        x: metrics.map((d) => d.k),
        y: metrics.map((d) => d.davies_bouldin_index),
        yaxis: "y2",
        line: { color: COLORS.blue, width: 3 },
        marker: { size: 7 }
      }
    ], baseLayout({
      margin: { l: 62, r: 66, t: 8, b: 48 },
      xaxis: { title: tr("candidateK"), dtick: 1 },
      yaxis: { title: tr("metricSilhouette") },
      yaxis2: {
        title: tr("metricDavies"),
        overlaying: "y",
        side: "right",
        showgrid: false,
        zeroline: false,
        ticks: "outside",
        tickfont: axisTickFont(),
        titlefont: axisTitleFont()
      },
      legend: { orientation: "h", y: 1.16, x: 0 }
    }), config());
  }

  function renderClusterProfiles(state) {
    const container = document.getElementById("cluster-cards");
    container.innerHTML = state.clusterSummary
      .map((cluster) => `
        <article class="cluster-card fade-in is-visible" style="--cluster-color: ${COLORS.clusters[cluster.cluster_id]}">
          <h3>${escapeHtml(clusterName(cluster))}</h3>
          <div class="cluster-meta">
            <span>${cluster.country_count} ${countryWord(cluster.country_count)}</span>
            <span>${formatNumber(cluster.share_of_countries_pct, 1)}% ${tr("sampleLabel")}</span>
          </div>
          <p>${escapeHtml(lang().clusterDescriptions[cluster.cluster_id])}</p>
          <p><strong>${escapeHtml(tr("whatToNotice"))}</strong> ${escapeHtml(lang().clusterStrengths[cluster.cluster_id])}</p>
          <p><strong>${escapeHtml(tr("watchpoint"))}</strong> ${escapeHtml(lang().clusterChallenges[cluster.cluster_id])}</p>
          <p><strong>${escapeHtml(tr("representativeCountries"))}</strong> ${escapeHtml(formatSampleCountries(cluster.sample_countries))}</p>
        </article>
      `)
      .join("");

    const selectedFeatures = [
      "renewable_capacity_per_million_people_mw",
      "renewable_electricity_share_pct",
      "solar_share_of_renewable_capacity_pct",
      "hydropower_share_of_renewable_capacity_pct",
      "electricity_consumption_per_capita_kwh",
      "total_energy_intensity_of_gdp_mj_per_usd",
      "ghg_per_capita_t_co2eq_per_capita",
      "gdp_per_capita_constant_2015_usd"
    ];

    const z = state.clusterSummary.map((cluster) => {
      return selectedFeatures.map((feature) => {
        const row = state.clusterProfiles.find((d) => d.cluster_id === cluster.cluster_id && d.feature_name === feature);
        return row ? row.z_score_relative_to_global_mean : null;
      });
    });

    Plotly.react("cluster-heatmap", [{
      type: "heatmap",
      x: selectedFeatures.map(labelFeature),
      y: state.clusterSummary.map(clusterShortName),
      customdata: state.clusterSummary.map(clusterName),
      z,
      zmid: 0,
      colorscale: [
        [0, "#E8B19F"],
        [0.5, "#F4F1EA"],
        [1, "#2F8466"]
      ],
      hovertemplate: "<b>%{y}</b><br>%{x}: %{z:.2f}z<extra></extra>"
    }], baseLayout({
      margin: { l: 164, r: 24, t: 12, b: 168 },
      xaxis: { automargin: true, tickangle: -32 },
      yaxis: { automargin: true }
    }), config());
  }

  function setupExplorer(state) {
    const countrySelect = document.getElementById("country-select");
    const clusterSelect = document.getElementById("cluster-select");
    const peerStats = buildPeerStats(state.clustered);

    function populateClusterOptions() {
      const currentValue = clusterSelect.value || "all";
      clusterSelect.innerHTML = [
        `<option value="all">${escapeHtml(tr("allClusters"))}</option>`,
        ...state.clusterSummary.map((d) => `<option value="${d.cluster_id}">${escapeHtml(clusterName(d))}</option>`)
      ].join("");
      clusterSelect.value = [...clusterSelect.options].some((option) => option.value === currentValue)
        ? currentValue
        : "all";
    }

    function populateCountries(preferredIso) {
      const selectedCluster = clusterSelect.value;
      const countries = state.clustered
        .filter((d) => selectedCluster === "all" || String(d.cluster_id) === selectedCluster)
        .sort((a, b) => displayCountry(a).localeCompare(displayCountry(b), lang().locale));
      countrySelect.innerHTML = countries
        .map((d) => `<option value="${escapeHtml(d.iso3)}">${escapeHtml(displayCountry(d))}</option>`)
        .join("");

      const nextCountry = countries.find((d) => d.iso3 === preferredIso) || countries[0];
      if (nextCountry) {
        countrySelect.value = nextCountry.iso3;
      }
    }

    function update() {
      const country = state.clustered.find((d) => d.iso3 === countrySelect.value) || state.clustered[0];
      const peers = nearestPeers(state.clustered, country, peerStats);
      renderCountryCard(country);
      renderTechnologyChart(country);
      renderCountryComparison(state.clustered, country);
      renderPeerDistanceChart(peers, country);
      renderPeerList(peers);
    }

    function refresh() {
      const selectedIso = countrySelect.value;
      populateClusterOptions();
      populateCountries(selectedIso);
      update();
    }

    clusterSelect.addEventListener("change", () => {
      populateCountries(countrySelect.value);
      update();
    });
    countrySelect.addEventListener("change", update);

    populateClusterOptions();
    populateCountries();
    const defaultCountry = state.clustered.find((d) => d.iso3 === "USA") || state.clustered[0];
    if (defaultCountry) {
      clusterSelect.value = "all";
      countrySelect.value = defaultCountry.iso3;
    }
    update();

    return { refresh, update };
  }

  function renderCountryCard(country) {
    const card = document.getElementById("country-card");
    card.style.setProperty("--cluster-color", COLORS.clusters[country.cluster_id]);
    card.innerHTML = `
      <p class="eyebrow">${escapeHtml(tr("selectedCountry"))}</p>
      <h3>${escapeHtml(displayCountry(country))}</h3>
      <span class="cluster-pill">${escapeHtml(clusterName(country))}</span>
      <p>${escapeHtml(translateRegion(country.region))} · ${escapeHtml(translateIncome(country.income_group))}</p>
      <div class="country-stats">
        <div><span>${escapeHtml(tr("renewableShare"))}</span><strong>${formatPercent(country.renewable_electricity_share_pct)}</strong></div>
        <div><span>${escapeHtml(tr("gdpPerCapita"))}</span><strong>${formatMoney(country.gdp_per_capita_constant_2015_usd)}</strong></div>
        <div><span>${escapeHtml(tr("emissionsPerCapita"))}</span><strong>${formatNumber(country.ghg_per_capita_t_co2eq_per_capita, 1)} t</strong></div>
        <div><span>${escapeHtml(tr("electricityPerCapita"))}</span><strong>${formatInteger(country.electricity_consumption_per_capita_kwh)} kWh</strong></div>
      </div>
    `;
  }

  function renderTechnologyChart(country) {
    const labels = [
      lang().technologyLabels.solar,
      lang().technologyLabels.wind,
      lang().technologyLabels.hydro,
      lang().technologyLabels.bioGeo
    ];
    const values = [
      country.solar_share_of_renewable_capacity_pct,
      country.wind_share_of_renewable_capacity_pct,
      country.hydropower_share_of_renewable_capacity_pct,
      country.bioenergy_geothermal_share_of_renewable_capacity_pct
    ].map((v) => isFiniteNumber(v) ? v : 0);

    Plotly.react("technology-chart", [{
      type: "bar",
      x: values,
      y: labels,
      orientation: "h",
      marker: { color: [COLORS.amber, COLORS.blue, COLORS.green, COLORS.teal] },
      hovertemplate: "<b>%{y}</b><br>%{x:.1f}%<extra></extra>"
    }], baseLayout({
      margin: { l: 92, r: 22, t: 6, b: 36 },
      xaxis: { ticksuffix: "%", range: [0, 100] }
    }), config());
  }

  function renderCountryComparison(data, country) {
    const peers = data.filter((d) => d.cluster_id === country.cluster_id);
    const metrics = [
      [lang().comparisonMetrics.renewableShare, "renewable_electricity_share_pct"],
      [lang().comparisonMetrics.renewableCapacity, "renewable_capacity_per_million_people_mw"],
      [lang().comparisonMetrics.emissions, "ghg_per_capita_t_co2eq_per_capita"],
      [lang().comparisonMetrics.gdpPerCapita, "gdp_per_capita_constant_2015_usd"]
    ];

    const countryValues = metrics.map(([, key]) => normalizeMetric(country[key], data, key));
    const clusterValues = metrics.map(([, key]) => normalizeMetric(avg(peers, key), data, key));

    Plotly.react("country-compare-chart", [
      {
        type: "bar",
        name: displayCountry(country),
        x: metrics.map((m) => m[0]),
        y: countryValues,
        marker: { color: COLORS.clusters[country.cluster_id] }
      },
      {
        type: "bar",
        name: tr("clusterAverage"),
        x: metrics.map((m) => m[0]),
        y: clusterValues,
        marker: { color: "#B7C0CB" }
      }
    ], baseLayout({
      barmode: "group",
      margin: { l: 52, r: 22, t: 6, b: 92 },
      yaxis: { title: tr("indexedScore"), range: [0, 100] },
      xaxis: { automargin: true, tickangle: -18 },
      legend: { orientation: "h", y: 1.2, x: 0 }
    }), config());
  }

  function renderPeerDistanceChart(peers, country) {
    const ordered = [...peers].reverse();
    Plotly.react("peer-distance-chart", [{
      type: "bar",
      orientation: "h",
      x: ordered.map((d) => d.distance),
      y: ordered.map(displayCountry),
      marker: { color: COLORS.clusters[country.cluster_id] },
      customdata: ordered.map((d) => [translateRegion(d.region), translateIncome(d.income_group)]),
      hovertemplate:
        `<b>%{y}</b><br>${tr("profileDistance")}: %{x:.2f}<br>` +
        `${tr("region")}: %{customdata[0]}<br>` +
        `${tr("incomeGroup")}: %{customdata[1]}<extra></extra>`
    }], baseLayout({
      margin: { l: 196, r: 28, t: 8, b: 48 },
      xaxis: { title: tr("profileDistanceStandardized") }
    }), config());
  }

  function renderPeerList(peers) {
    const list = document.getElementById("peer-list");
    list.innerHTML = peers.map((peer) => `
      <div class="peer-item">
        <strong>${escapeHtml(displayCountry(peer))}</strong>
        <span>${escapeHtml(translateRegion(peer.region))}</span>
        <span>${escapeHtml(tr("profileDistance"))} ${formatNumber(peer.distance, 2)}</span>
      </div>
    `).join("");
  }

  function buildPeerStats(data) {
    return PEER_DISTANCE_FEATURES.reduce((stats, feature) => {
      const values = data.map((row) => Number(row[feature])).filter(Number.isFinite).sort((a, b) => a - b);
      const mean = values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : 0;
      const variance = values.length > 1
        ? values.reduce((sum, value) => sum + ((value - mean) ** 2), 0) / (values.length - 1)
        : 0;
      stats[feature] = {
        mean,
        median: median(values),
        std: variance > 0 ? Math.sqrt(variance) : 1
      };
      return stats;
    }, {});
  }

  function nearestPeers(data, country, stats) {
    return data
      .filter((d) => d.cluster_id === country.cluster_id && d.iso3 !== country.iso3)
      .map((d) => ({
        ...d,
        distance: featureDistance(d, country, stats)
      }))
      .sort((a, b) => a.distance - b.distance)
      .slice(0, 5);
  }

  function featureDistance(left, right, stats) {
    const squared = PEER_DISTANCE_FEATURES.map((feature) => {
      const leftValue = standardizedFeature(left, feature, stats[feature]);
      const rightValue = standardizedFeature(right, feature, stats[feature]);
      return (leftValue - rightValue) ** 2;
    });
    return Math.sqrt(squared.reduce((sum, value) => sum + value, 0));
  }

  function standardizedFeature(row, feature, stats) {
    const value = Number(row[feature]);
    const numeric = Number.isFinite(value) ? value : stats.median;
    return (numeric - stats.mean) / stats.std;
  }

  function median(values) {
    if (!values.length) return 0;
    const middle = Math.floor(values.length / 2);
    return values.length % 2
      ? values[middle]
      : (values[middle - 1] + values[middle]) / 2;
  }

  function setupNavigation() {
    const button = document.querySelector(".nav-toggle");
    const nav = document.getElementById("chapter-nav");
    const progress = document.getElementById("scroll-progress-bar");
    if (!button || !nav) return;

    button.addEventListener("click", () => {
      const open = document.body.classList.toggle("nav-open");
      button.setAttribute("aria-expanded", String(open));
    });

    nav.addEventListener("click", (event) => {
      const link = event.target.closest("a");
      if (link) {
        document.body.classList.remove("nav-open");
        button.setAttribute("aria-expanded", "false");
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !document.body.classList.contains("nav-open")) return;
      document.body.classList.remove("nav-open");
      button.setAttribute("aria-expanded", "false");
      button.focus();
    });

    const links = [...nav.querySelectorAll("a[href^='#']")];
    const sections = links
      .map((link) => document.getElementById(link.getAttribute("href").slice(1)))
      .filter(Boolean);

    const setActiveSection = (id) => {
      links.forEach((link) => {
        const isActive = link.getAttribute("href") === `#${id}`;
        link.classList.toggle("is-active", isActive);
        if (isActive) {
          link.setAttribute("aria-current", "location");
        } else {
          link.removeAttribute("aria-current");
        }
      });
    };

    const syncActiveSection = () => {
      if (!sections.length) return;
      const activationLine = window.innerHeight * 0.36;
      const current = sections.reduce((active, section) => {
        return section.getBoundingClientRect().top <= activationLine ? section : active;
      }, sections[0]);
      setActiveSection(current.id);
    };

    if ("IntersectionObserver" in window && sections.length) {
      const observer = new IntersectionObserver((entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
        if (visible) setActiveSection(visible.target.id);
      }, {
        rootMargin: "-30% 0px -55% 0px",
        threshold: [0.12, 0.28, 0.5]
      });

      sections.forEach((section) => observer.observe(section));
    }

    let ticking = false;
    const updateProgress = () => {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      const percent = scrollable > 0 ? (window.scrollY / scrollable) * 100 : 0;
      if (progress) progress.style.width = `${Math.min(100, Math.max(0, percent))}%`;
      syncActiveSection();
      ticking = false;
    };

    window.addEventListener("scroll", () => {
      if (!ticking) {
        window.requestAnimationFrame(updateProgress);
        ticking = true;
      }
    }, { passive: true });

    updateProgress();
  }

  function setupFooterLinks() {
    document.querySelectorAll("[data-contact-link]").forEach((link) => {
      const config = CONTACT_LINKS[link.dataset.contactLink];
      if (!config) return;
      link.setAttribute("href", config.href);
      link.dataset.linkStatus = config.status;
      if (config.href.startsWith("http")) {
        link.setAttribute("target", "_blank");
        link.setAttribute("rel", "noopener noreferrer");
      } else {
        link.removeAttribute("target");
        link.removeAttribute("rel");
      }
      link.removeAttribute("title");
    });
  }

  function setupLanguageSwitcher() {
    const buttons = [...document.querySelectorAll(".language-option")];
    if (!buttons.length) return;

    buttons.forEach((button) => {
      button.addEventListener("click", () => applyLanguage(button.dataset.lang));
    });

    applyLanguage("en");
  }

  function applyLanguage(langCode) {
    const nextLanguage = I18N[langCode] ? langCode : "en";
    if (currentLanguage === nextLanguage && document.body.dataset.lang === nextLanguage) return;
    currentLanguage = nextLanguage;
    document.documentElement.lang = lang().htmlLang;
    document.body.dataset.lang = currentLanguage;
    document.title = tr("pageTitle");

    document.querySelectorAll("[data-i18n-content]").forEach((node) => {
      const key = node.dataset.i18nContent;
      if (tr(key)) node.setAttribute("content", tr(key));
    });

    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const key = node.dataset.i18n;
      if (tr(key)) node.textContent = tr(key);
    });

    document.querySelectorAll("[data-i18n-aria-label]").forEach((node) => {
      const key = node.dataset.i18nAriaLabel;
      if (tr(key)) node.setAttribute("aria-label", tr(key));
    });

    document.querySelectorAll(".language-option").forEach((button) => {
      const isActive = button.dataset.lang === currentLanguage;
      button.classList.toggle("is-active", isActive);
      button.setAttribute("aria-pressed", String(isActive));
    });

    const liveRegion = document.querySelector(".language-status");
    if (liveRegion) liveRegion.textContent = tr("status");

    renderLocalizedData();
  }

  function setupReveal() {
    const sections = document.querySelectorAll(
      ".section, .viz-card, .kpi-card, .source-card, .insight-card, .cluster-card, .callout"
    );
    sections.forEach((section) => section.classList.add("fade-in"));

    if (!("IntersectionObserver" in window)) {
      sections.forEach((section) => section.classList.add("is-visible"));
      return;
    }

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });

    sections.forEach((section) => observer.observe(section));
  }

  function setupResponsivePlots() {
    const plots = [...document.querySelectorAll(".plot")];
    window.addEventListener("resize", debounce(() => {
      plots.forEach((plot) => {
        if (plot.data) Plotly.Plots.resize(plot);
      });
    }, 180), { passive: true });
  }

  function baseLayout(overrides) {
    const base = {
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)",
      font: {
        family: "Inter, Arial, Helvetica, sans-serif",
        color: COLORS.ink,
        size: 12
      },
      colorway: [COLORS.blue, COLORS.green, COLORS.amber, COLORS.teal],
      margin: { l: 52, r: 24, t: 16, b: 46 },
      hoverlabel: {
        bgcolor: "#0A111C",
        bordercolor: "#0A111C",
        font: { color: "#FFFCF4", family: "Inter, Arial, Helvetica, sans-serif", size: 12 }
      },
      legend: {
        orientation: "h",
        x: 0,
        y: 1.08,
        bgcolor: "rgba(255,255,255,0)",
        font: { color: COLORS.muted, size: 12 }
      },
      xaxis: axisBase(),
      yaxis: axisBase(),
      bargap: 0.32
    };
    return mergeLayout(base, overrides || {});
  }

  function axisBase() {
    return {
      automargin: true,
      gridcolor: COLORS.line,
      zeroline: false,
      ticks: "outside",
      ticklen: 4,
      tickcolor: COLORS.line,
      tickfont: axisTickFont(),
      titlefont: axisTitleFont()
    };
  }

  function axisTickFont() {
    return {
      family: "Inter, Arial, Helvetica, sans-serif",
      color: COLORS.muted,
      size: 11
    };
  }

  function axisTitleFont() {
    return {
      family: "Inter, Arial, Helvetica, sans-serif",
      color: COLORS.ink,
      size: 12
    };
  }

  function mergeLayout(target, source) {
    const output = { ...target };
    Object.entries(source).forEach(([key, value]) => {
      if (value && typeof value === "object" && !Array.isArray(value) && target[key] && typeof target[key] === "object") {
        output[key] = mergeLayout(target[key], value);
      } else {
        output[key] = value;
      }
    });
    return output;
  }

  function config() {
    return {
      responsive: true,
      displayModeBar: false
    };
  }

  function lang() {
    return I18N[currentLanguage] || I18N.en;
  }

  function tr(key) {
    return lang()[key] ?? I18N.en[key] ?? key;
  }

  function clusterName(row) {
    return lang().clusterNames[row.cluster_id] || I18N.en.clusterNames[row.cluster_id] || row.cluster_name;
  }

  function clusterShortName(row) {
    return lang().clusterShortNames[row.cluster_id] || clusterName(row);
  }

  function translateRegion(value) {
    return lang().regionLabels[value] || I18N.en.regionLabels[value] || value;
  }

  function translateIncome(value) {
    return lang().incomeLabels[value] || I18N.en.incomeLabels[value] || value;
  }

  function displayCountry(row) {
    if (!row) return tr("notAvailable");
    const fallback = String(row.country_name || "");
    const iso2 = String(row.iso2 || "").toUpperCase();
    if (!iso2) return fallback;

    try {
      const displayNames = new Intl.DisplayNames([lang().locale], { type: "region" });
      return displayNames.of(iso2) || fallback;
    } catch (error) {
      return fallback;
    }
  }

  function translateCountryName(countryName) {
    const fallback = String(countryName || "").trim();
    if (!fallback || !appState?.clustered) return fallback;
    const normalized = fallback.toLocaleLowerCase("en");
    const match = appState.clustered.find((country) => (
      String(country.country_name || "").toLocaleLowerCase("en") === normalized
    ));
    return match ? displayCountry(match) : fallback;
  }

  function formatSampleCountries(value) {
    return String(value || "")
      .split(";")
      .map((country) => translateCountryName(country))
      .filter(Boolean)
      .join(", ");
  }

  function labelFeature(name) {
    return lang().featureLabels[name] || I18N.en.featureLabels[name] || String(name).replace(/_/g, " ");
  }

  function labelFeaturePair(first, second) {
    return `${labelFeature(first)}<br>${labelFeature(second)}`;
  }

  function countryWord(count) {
    return Number(count) === 1 ? tr("countrySingular") : tr("countryPlural");
  }

  function avg(rows, key) {
    const values = rows.map((r) => Number(r[key])).filter(Number.isFinite);
    return values.length ? values.reduce((a, b) => a + b, 0) / values.length : null;
  }

  function formatAverage(rows, key, decimals) {
    return formatNumber(avg(rows, key), decimals);
  }

  function normalizeMetric(value, rows, key) {
    const values = rows.map((r) => Number(r[key])).filter(Number.isFinite);
    const min = Math.min(...values);
    const max = Math.max(...values);
    const numeric = Number(value);
    if (!Number.isFinite(numeric) || min === max) return 0;
    return ((numeric - min) / (max - min)) * 100;
  }

  function isFiniteNumber(value) {
    return Number.isFinite(Number(value));
  }

  function numberFormatter(maximumFractionDigits) {
    return new Intl.NumberFormat(lang().locale, { maximumFractionDigits });
  }

  function formatNumber(value, decimals) {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return tr("notAvailable");
    return numberFormatter(decimals).format(Number(numeric.toFixed(decimals)));
  }

  function formatInteger(value) {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return tr("notAvailable");
    return new Intl.NumberFormat(lang().locale, { maximumFractionDigits: 0 }).format(numeric);
  }

  function formatPercent(value) {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return tr("notAvailable");
    return `${numberFormatter(1).format(Number(numeric.toFixed(1)))}%`;
  }

  function formatMoney(value) {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return tr("notAvailable");
    return new Intl.NumberFormat(lang().locale, {
      style: "currency",
      currency: "USD",
      maximumFractionDigits: 0
    }).format(numeric);
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function debounce(fn, wait) {
    let timeout;
    return function (...args) {
      window.clearTimeout(timeout);
      timeout = window.setTimeout(() => fn.apply(this, args), wait);
    };
  }

  function showPlotlyFallback() {
    document.querySelectorAll(".plot").forEach((element) => {
      element.innerHTML = `<p class="method-note">${escapeHtml(tr("plotlyFallback"))}</p>`;
    });
  }

  function showDataError(error) {
    const message = document.createElement("div");
    message.className = "method-note";
    message.textContent = `${tr("dataErrorPrefix")} ${error.message}. ${tr("dataErrorSuffix")}`;
    document.querySelector("main").prepend(message);
  }
})();
