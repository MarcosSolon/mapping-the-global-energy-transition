# Design System

Project: Mapping the Global Energy Transition  
Purpose: Blueprint for a premium interactive Data Science story about country energy-transition profiles.  
Status: Design direction only. No implementation, code, layout migration or dataset change is included in this document.

---

## 1. Visual Concept

### Name

**The Energy Transition Atlas**

### Core Idea

The experience should feel like a quiet, high-end analytical atlas: part scientific report, part editorial data story, part interactive strategy briefing.

The visual system should not feel like a dashboard page with charts placed into cards. It should feel like a guided exploration through a global system: countries, energy infrastructure, emissions, technology mix and development context.

### Narrative Role

The identity reinforces the central finding: the energy transition is not a single race. It is a set of measurable profiles shaped by infrastructure, resource mix, demand and economic context.

### Design Keywords

- Atlas
- Field notes
- Scientific editorial
- Infrastructure map
- Analytical calm
- Premium restraint
- Data-first storytelling

---

## 2. Moodboard Description

The moodboard should combine:

- Scientific atlases and climate reports: precise, spacious, annotated, measured.
- Premium editorial interactives: large typography, strong pacing, immersive section breaks.
- Infrastructure photography: solar fields, wind corridors, grid lines, hydro systems, night-time electricity networks.
- Technical field documentation: coordinate grids, thin rules, numbered observations, small metadata labels.
- Minimal product interfaces: crisp controls, restrained states, clear hierarchy.

Avoid:

- Sports editorial rhythm.
- Tournament brackets, scorecard logic or ranking-first composition.
- Heavy hero-card layouts.
- Corporate slide-deck panels.
- Generic SaaS dashboard surfaces.
- Decorative energy clichés such as glowing bulbs, abstract green leaves or excessive gradients.

---

## 3. Design Philosophy

### Principle 1: Insight Before Interface

Each section should open with the conclusion or tension the reader should understand, then reveal the chart or method that supports it.

Why it matters: the project is technical, but the audience should not have to decode the interface before understanding the story.

### Principle 2: Editorial Flow, Analytical Backbone

The page should read like a premium report, but every visual component must connect to a validated analytical output.

Why it matters: this protects scientific credibility while making the project accessible to hiring managers and business stakeholders.

### Principle 3: Asymmetry With Discipline

Use asymmetric layouts, offset titles and annotation rails, but anchor them to a consistent grid.

Why it matters: asymmetry makes the site feel custom and memorable; disciplined spacing keeps it trustworthy.

### Principle 4: Motion as Orientation

Animations should help the reader understand movement through the story. They should not compete with the data.

Why it matters: subtle motion can create a Locomotive-inspired premium feeling without turning the project into a visual-effects demo.

### Principle 5: Data as Texture

Maps, charts, labels, grids and country metadata should become part of the visual identity.

Why it matters: this differentiates the project from template websites and makes the analysis itself the design material.

---

## 4. Color Palette

### Palette Philosophy

The palette should feel like energy infrastructure viewed through a scientific lens: dark analytical base, clean paper surfaces, renewable green as a signal, and controlled secondary colors for technology profiles.

Use color to encode meaning, not decoration.

### Core Colors

| Role | Color Name | Hex | Usage |
|---|---:|---:|---|
| Primary background | Carbon Ink | `#101820` | Immersive dark sections, hero, map environments |
| Secondary background | Graphite Blue | `#182634` | Alternating editorial bands |
| Paper surface | Signal White | `#F7F8F5` | Reading sections, chart backgrounds |
| Soft surface | Mist Gray | `#E9EEE9` | Dividers, subtle panels, inactive UI |
| Primary text on light | Deep Charcoal | `#17212B` | Body text and headings |
| Primary text on dark | Clean White | `#F8FAF7` | Dark section typography |
| Renewable accent | Renewable Green | `#3FA76D` | Positive renewable signals, key highlights |
| Electric accent | Grid Cyan | `#4DA3B4` | Electricity systems, interaction states |
| Hydro profile | Hydro Blue | `#2E5E7E` | Hydro-dominant cluster identity |
| Solar profile | Solar Gold | `#D7A441` | Solar-oriented signals, used sparingly |
| Caution accent | Audit Rust | `#B65C3A` | Limitations, caveats, below-average signals |

### Cluster Color Direction

Cluster colors should be distinct but not loud:

- Advanced Renewable Capacity Leaders: deep blue-green or carbon-teal.
- Hydro-Renewable Electricity Systems: hydro blue.
- Solar-Leaning Low-Renewable-Share Systems: muted solar gold.

Do not use saturated red/green oppositions that imply good/bad performance.

### Why This Fits Energy Transition

The palette separates analytical authority from energy-sector meaning. Green is not the whole identity; it is a signal within a broader system of infrastructure, electricity and emissions.

---

## 5. Typography System

Do not rely on a single type style. Use a three-role typography system:

### Display Typography

Use a large editorial display style for section openings and major statements.

Characteristics:

- High contrast or refined editorial character.
- Large scale.
- Tight but readable line length.
- Used sparingly.

Purpose: gives the project a premium story identity rather than a dashboard identity.

### Reading Typography

Use a highly legible neutral text style for paragraphs, chart descriptions and explanatory copy.

Characteristics:

- Calm, modern, low-friction.
- Excellent readability at medium sizes.
- Avoid overly geometric or tech-startup stiffness.

Purpose: keeps the narrative professional and accessible.

### Data Typography

Use a tabular, technical style for KPIs, units, country codes, metric labels and metadata.

Characteristics:

- Tabular numerals.
- Compact.
- Precise.
- Used for numbers and labels, not long reading.

Purpose: adds scientific credibility without overwhelming the narrative.

### Suggested Type Scale

| Role | Desktop Size | Mobile Size | Usage |
|---|---:|---:|---|
| Hero title | 88-120px | 48-64px | Landing statement |
| Chapter title | 56-80px | 36-44px | Major section starts |
| Section heading | 36-48px | 28-34px | Analytical sections |
| Subheading | 22-28px | 20-24px | Chart groups, profile summaries |
| Body | 17-19px | 16-18px | Narrative text |
| Caption | 13-15px | 13-14px | Chart explanations |
| Metadata | 11-12px | 11-12px | Units, source notes |

### Why This Reinforces the Narrative

Large editorial type gives the project authority and rhythm. Neutral reading type keeps the analysis clear. Data typography makes metrics feel deliberate rather than decorative.

---

## 6. Grid System

### Core Grid

Use a 12-column desktop grid with asymmetric content zones:

- 2 columns: section index, metadata, small annotations.
- 6 columns: main narrative and primary chart area.
- 4 columns: supporting charts, callouts or contextual notes.

### Layout Modes

1. **Atlas Mode**
   - Large visual on one side.
   - Narrative and annotations offset on the other.
   - Best for maps and cluster overview.

2. **Field Note Mode**
   - Narrow text column.
   - Wide chart or data table.
   - Best for methodology and limitations.

3. **Comparison Mode**
   - Split asymmetric panels.
   - One dominant chart, one explanatory rail.
   - Best for cluster profiles and country explorer.

4. **Immersive Mode**
   - Full-width map, image or chart.
   - Minimal overlay text.
   - Best for hero and major transitions.

### Responsive Behavior

- Desktop: asymmetric 12-column composition.
- Tablet: 8-column composition with annotation rail collapsed below charts.
- Mobile: single-column flow with sticky section markers removed or minimized.

### Why This Differs From the Current Site

The current structure is section-card-grid oriented. The new system should feel like an unfolding editorial atlas, with variable section composition and intentional imbalance.

---

## 7. Spacing System

### Philosophy

Whitespace should feel strategic, not empty. Use it to slow the reader down before major analytical moments.

### Spacing Tokens

| Token | Value | Usage |
|---|---:|---|
| `space-2xs` | 4px | Tight label spacing |
| `space-xs` | 8px | Metadata groups |
| `space-sm` | 16px | Paragraph rhythm |
| `space-md` | 24px | Chart label groups |
| `space-lg` | 40px | Component separation |
| `space-xl` | 72px | Section internal rhythm |
| `space-2xl` | 112px | Chapter transitions |
| `space-3xl` | 160px | Immersive section separation |

### Section Rhythm

Alternate dense and open sections:

1. Hero: immersive, spacious.
2. Executive summary: concise, immediate.
3. Why it matters: open and explanatory.
4. Data and methodology: denser, structured.
5. Clustering and profiles: visual-heavy.
6. Explorer: interactive, focused.
7. Implications and limitations: calm, reflective.

### Why This Fits the Project

The analysis has technical weight. Generous spacing prevents the reader from feeling trapped in a dashboard wall of charts.

---

## 8. Border Radius

Use restrained geometry:

| Element | Radius |
|---|---:|
| Primary chart containers | 0-4px |
| Small controls | 4px |
| Buttons | 999px only for compact pills, otherwise 4px |
| Tooltips | 4px |
| Cluster profile plates | 2-6px |
| Full-width sections | 0px |

Avoid large rounded cards. The project should feel precise and infrastructural, not soft SaaS.

---

## 9. Shadows

### Philosophy

Avoid decorative shadows. Use depth through contrast, layering, borders and whitespace.

### Shadow Rules

- Default components: no shadow.
- Interactive overlays: subtle shadow only.
- Tooltips and dropdowns: small, crisp elevation.
- Avoid floating card stacks.

### Suggested Shadow Scale

| Role | Treatment |
|---|---|
| None | Most charts and panels |
| Micro | `0 2px 8px rgba(16, 24, 32, 0.08)` |
| Overlay | `0 12px 32px rgba(16, 24, 32, 0.18)` |

### Why

Low-shadow design feels more editorial and scientific. It keeps attention on the data rather than the component surfaces.

---

## 10. Cards

### Rename the Pattern

Avoid thinking in generic "cards." Use:

- **Data plates**
- **Profile panels**
- **Observation blocks**
- **Metric strips**
- **Annotation rails**

### Card Rules

- Cards should not dominate page structure.
- No cards inside cards.
- Use cards only for repeated profile summaries, country comparison modules and compact observations.
- Prefer horizontal rules, background bands and grid placement over boxed surfaces.

### Profile Panel Structure

Each cluster profile should include:

1. Profile number.
2. Descriptive label.
3. Country count.
4. One-sentence profile definition.
5. "What to notice."
6. "Watchpoint."
7. Representative countries.

### Why

The project is about systems and profiles. Over-carded layouts make it feel like a dashboard template instead of a flagship interactive report.

---

## 11. Buttons

### Style

Buttons should be minimal, precise and text-led.

Types:

- Primary text button with thin outline or filled dark surface.
- Secondary text link with animated underline.
- Icon button only for utility controls.
- Segmented control for cluster filters.

### Interaction

- Hover: slight text shift or underline expansion.
- Active: color inversion or left-border signal.
- Focus: visible outline with high contrast.

### Copy Style

Use action-oriented labels:

- "Explore countries"
- "Compare profiles"
- "View methodology"
- "Reset filters"

Avoid generic labels:

- "Learn more"
- "Submit"
- "Click here"

### Why

Button behavior should support exploration, not create a product-marketing feel.

---

## 12. Navigation Style

### Recommended Direction

Replace the conventional top navigation with a more editorial navigation system:

- Minimal top identity mark.
- Vertical chapter index on desktop.
- Progress indicator tied to scroll.
- Collapsible menu on tablet/mobile.

### Desktop Navigation

Left-side rail:

- Small project mark.
- Chapter numbers.
- Current section highlight.
- Optional progress line.

Top-right:

- One utility action: "Country Explorer."

### Mobile Navigation

- Compact top bar.
- Menu opens as a clean chapter list.
- No heavy overlay animation.

### Why

This creates a custom editorial experience and breaks away from the current website structure and any Roland Garros-like page rhythm.

---

## 13. Footer Concept

### Footer Role

The footer should feel like the closing page of a research brief, not a marketing footer.

### Content

- Project title.
- One-line methodology note.
- Data sources.
- GitHub.
- LinkedIn.
- License.
- Last updated date.

### Visual Treatment

- Dark carbon background.
- Thin top rule.
- Compact metadata layout.
- No large CTA block.

### Why

The project should end with credibility and traceability, not a sales-style conclusion.

---

## 14. Section Transitions

### Transition Types

1. **Cut Transition**
   - Hard background shift from light to dark.
   - Use before major analytical chapters.

2. **Map Transition**
   - World map or grid slowly reveals behind text.
   - Use before cluster overview.

3. **Metric Transition**
   - Large number or short analytical phrase appears before chart.
   - Use before validation or findings.

4. **Quiet Transition**
   - More whitespace, no animation.
   - Use before limitations.

### Avoid

- Excessive parallax.
- Full-page scroll hijacking.
- Long animated intros.
- Decorative transitions unrelated to the data.

### Why

The reader should feel movement through an argument, not through a slideshow.

---

## 15. Animation Principles

### Philosophy

Motion should feel calm, precise and purposeful.

### Allowed Animation

- Slow fade and slight vertical reveal for text.
- Chart elements draw in once.
- Map color fills gently.
- Annotation lines extend subtly.
- Hover states reveal extra metadata.
- Country selector transitions update charts smoothly.

### Timing

| Animation | Duration |
|---|---:|
| Text reveal | 400-650ms |
| Chart draw | 700-1000ms |
| Hover state | 120-180ms |
| Section background shift | 500-800ms |

### Easing

Use smooth, non-bouncy easing. Motion should feel engineered, not playful.

### Accessibility

Respect reduced-motion preferences. All content must remain understandable without animation.

### Why

Locomotive-inspired experiences often use motion to build rhythm. For this project, motion should help readers orient themselves across complex analysis.

---

## 16. Iconography

### Style

Use thin-line, technical icons with consistent stroke width.

Icon categories:

- Grid
- Map
- Electricity
- Solar
- Wind
- Hydro
- Emissions
- Economy
- Population
- Data source

### Rules

- Icons should support scanning, not decorate paragraphs.
- Use icons sparingly.
- Avoid generic energy icons such as light bulbs or leaf symbols.
- Avoid filled cartoon icons.

### Why

Technical line icons reinforce the scientific atlas concept and avoid corporate sustainability clichés.

---

## 17. Illustration Style

### Direction

Use data-derived or infrastructure-derived illustration, not decorative vector scenes.

Acceptable illustration types:

- Abstract grid based on latitude/longitude.
- Thin-line country network diagrams.
- Simplified energy infrastructure silhouettes.
- Map fragments.
- Annotated data textures.
- Cropped renewable infrastructure photography.

### Photography

Use photography only when it adds narrative specificity:

- Wind corridors.
- Solar fields.
- Hydropower dams.
- Transmission infrastructure.
- Night grid imagery.

Avoid:

- Generic green landscapes.
- Stock-photo business people.
- Abstract glowing energy waves.
- Decorative hero-only imagery with no analytical connection.

### Why

Energy transition is physical infrastructure, not only a sustainability concept. The imagery should make that visible.

---

## 18. Graph Styling

### General Rules

- Charts should look like editorial evidence, not dashboard widgets.
- Use direct labeling where possible.
- Use fewer gridlines.
- Use chart subtitles to state the takeaway.
- Keep legends compact and close to the data.
- Avoid rainbow palettes.
- Avoid unnecessary 3D, fills or decorative effects.

### Chart Backgrounds

- Light chart background on reading sections.
- Dark chart background only for immersive map or overview moments.
- Use thin axis lines and muted gridlines.

### Typography

- Chart titles: editorial but concise.
- Axis labels: short, unit-aware.
- Tooltips: plain language first, metric detail second.

### Cluster Charts

Cluster charts should never imply ranking quality. Use neutral language:

- "Profile size"
- "Profile distance"
- "Above/below global mean"
- "Similar countries"

Avoid:

- "Best cluster"
- "Worst cluster"
- "Leaderboard"
- "Performance score"

### Why

The charts need to communicate segmentation, not competition.

---

## 19. Map Styling

### Direction

The map should feel like an analytical atlas, not a bright dashboard choropleth.

### Style Rules

- Low-saturation land/background.
- Thin country borders.
- Cluster colors with balanced luminance.
- No heavy drop shadows.
- Tooltip with country, profile, renewable share, emissions and GDP per capita.
- Optional annotation labels for selected countries only.

### Map Modes

1. **Profile Map**
   - Countries colored by cluster profile.
   - Used for overview.

2. **Focus Map**
   - Highlight selected country and peer group.
   - Used in Country Explorer.

3. **Texture Map**
   - Low-contrast background pattern.
   - Used as section transition, not as data chart.

### Why

The map is the project's strongest "global" signal. It should communicate geographic breadth without becoming a noisy dashboard layer.

---

## 20. Accessibility Considerations

### Color Accessibility

- Do not rely on color alone for cluster identity.
- Pair colors with labels, patterns or direct text.
- Ensure minimum contrast for text on dark and light sections.
- Avoid red/green performance encoding.

### Motion Accessibility

- Respect reduced-motion preferences.
- Do not depend on animation to reveal essential information.
- Avoid scroll hijacking.

### Keyboard Accessibility

- All filters and controls must be keyboard accessible.
- Focus states must be visible.
- Country selector and cluster selector must have labels.

### Screen Reader Support

- Use semantic section structure.
- Each chart should have an accessible summary.
- Tooltips should not be the only place where important information exists.

### Cognitive Accessibility

- One takeaway per chart.
- Short paragraphs.
- Clear section transitions.
- Technical terms introduced after the concept.

### Why

Trustworthy data storytelling must be understandable and usable by different readers, not only visually impressive.

---

## How This Identity Differs From The Roland Garros Project

Because this project is a scientific energy-transition case study, it should deliberately move away from any sports-event or tournament-like visual language.

### Key Differences

| Dimension | Roland Garros-Like Direction To Avoid | New Energy Transition Direction |
|---|---|---|
| Narrative structure | Event rhythm, match-like progression, ranking feel | Analytical atlas, evidence-led chapters |
| Visual tone | Sport editorial, dynamic competition | Scientific, infrastructural, calm |
| Color logic | Warm sport identity or court-inspired atmosphere | Carbon, grid, renewable and technology signals |
| Layout | Repeated editorial sections or card-led storytelling | Asymmetric atlas layouts and annotation rails |
| Interaction | Browse story moments | Compare profiles, countries and peer similarity |
| Data metaphor | Performance, tournament, result | System, transition profile, infrastructure pattern |
| Emotional tone | Energy, event, spectacle | Trust, depth, clarity, strategic insight |

### Why This Matters

The current project should not feel like another branded editorial story with a different topic. It needs its own logic: global systems, scientific comparability and measured uncertainty.

---

## Why This Better Fits An Energy Transition Case Study

Energy transition is complex, uneven and infrastructure-heavy. The design should therefore avoid both celebratory green branding and generic analytics dashboards.

This identity fits because:

- It treats countries as part of a global system rather than as ranked competitors.
- It makes uncertainty and limitations feel integrated, not apologetic.
- It gives maps and data enough visual authority to carry the story.
- It supports technical credibility without making the experience feel academic.
- It makes the project feel premium enough for portfolio review and clear enough for executive readers.

---

## Recommended Experience Structure For The Next Milestone

This is not an implementation plan, but a suggested structural direction for the redesign:

1. Immersive atlas hero.
2. One-screen executive thesis.
3. Global profile map with annotation rail.
4. Why rankings fail.
5. Data foundation as a source ledger.
6. Methodology as a compact process strip.
7. EDA as "why scale was removed."
8. Feature system as four analytical lenses.
9. K selection as a measured tradeoff.
10. Cluster profiles as three editorial plates.
11. Country explorer as a focused analysis workspace.
12. Key findings as evidence-backed observations.
13. Business implications as strategic questions.
14. Limitations as scientific guardrails.
15. Sources and reproducibility footer.

---

## Final Design Direction

Build a premium scientific atlas for energy-transition profiles.

The redesign should feel original, spacious and analytical. It should use asymmetry, data texture, restrained motion and editorial pacing to make the project memorable without compromising trust.

The best version of this website should make a reviewer think:

> This is not a dashboard dressed as a story. This is a serious Data Science project translated into a polished interactive analytical experience.
