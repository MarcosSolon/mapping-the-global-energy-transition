# Storytelling Website

Project: Mapping the Global Energy Transition

This folder contains a static scrollytelling website built with:

- HTML
- CSS
- Vanilla JavaScript
- Plotly.js

No React, Vue, Angular, Bootstrap, Tailwind or dashboard framework is used.

## Run Locally

From the project root:

```bash
python3 -m http.server 8000 --directory website
```

Then open:

```text
http://localhost:8000
```

Opening `index.html` directly from the filesystem may block CSV loading in some browsers. Use a local HTTP server.

## Data Used

The website reads static copies of finalized outputs from:

```text
website/assets/data/
```

These files are copies of already completed analytical outputs. The website does not rerun ETL, feature engineering, clustering or Power BI logic.

## Main Files

```text
index.html
styles/main.css
scripts/main.js
plotly/plotly.min.js
favicon.svg
robots.txt
sitemap.xml
images/official-wind-energy.jpg
images/official-solar-energy.jpg
assets/data/*.csv
```

## Image Notes

The hero uses the official wind and solar visual assets supplied for this publication. Official data sources are represented with text labels rather than trademarked logo files.

## Interaction Notes

The country explorer ranks nearest peers within the same cluster using standardized distance across the selected clustering features. This supports profile comparison while keeping the website aligned with the final clustering methodology.

## Accessibility

The site uses semantic sections, alt-aware image usage through CSS background context, ARIA labels for key regions and charts, keyboard-accessible navigation, sufficient contrast and reduced-motion support.
