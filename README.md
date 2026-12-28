# Daily Risk Intelligence Brief

An operations manager with sites across Indonesia has two questions each morning. Did anything happen that affects a site today, and which sites need the most preparation? This project answers the first with a one-page brief from public feeds, and the second with ten years of earthquake records queried in SQL.

**In short:** Python collects news headlines and official earthquake data, a person reviews what matters, SQL measures which sites are exposed, and Word and Excel files carry the result. Tests fail if a number on this page stops matching the data.

[Bahasa Indonesia](README.id.md) · [Methods in plain language](docs/METHODS.md) · [SQL queries](sql) · [Brief, 22 Dec 2026](briefs/2026-12-22.docx) · [Excel dashboard](dashboard/risk_dashboard.xlsx)

## The daily brief

<img src="reports/figures/brief_2026-12-22.png" alt="One-page Word brief in Indonesian for 22 December 2026 with three news issues, each split into fact, assessment, what is unverified and recommendation, followed by earthquakes near sites" width="560">

The 22 December 2026 edition, in Indonesian for local teams. Every issue separates the reported fact, the assessment, what is still unverified and who should act. The last section compares recent BMKG earthquakes with the site list: one of three in the past week, M5.1 at 134 km from Bandar Lampung, was close and shallow enough to ask that team for a status check.

This edition was rebuilt on 28 December from the same register, with BMKG coordinates collected that day, to add the site check. It uses no event after 22 December.

## What the manager should do

1. **Start earthquake readiness checks in Bengkulu and Jayapura.** They are the only capitals in the top five whether the search radius is 100, 150 or 200 km. Sofifi and Wamena come next: earthquakes there are frequent, but most are more than 100 km away. By contrast, 13 of the 38 capitals had none within 150 km.
2. **Watch, but do not escalate on the current count.** There were 29 M5+ earthquakes in the 30 days to 27 December 2026, against a median of 16. That is above usual, yet 90% of days in the past ten years were at or below this level, so it is not extreme.
3. **Confirm three news items from 22 December with local teams.** They cover holiday traffic leaving Jakarta, the relocation of 29 lost villages and guarded pump stations in West Jakarta. All three come from news reports only.
4. **Keep a person in charge of impact scores.** Two AI raters agreed only moderately on impact, so a score alone should not trigger an escalation.

## Findings

### Exposure

![Map of shallow M5+ earthquakes over ten years with the ten most exposed provincial capitals ranked](reports/figures/exposure_map.png)

| Rank | Capital | Active days | Earthquakes | Strongest | Latest |
|---:|---|---:|---:|---:|---|
| 1 | Sofifi | 54 | 74 | M6.3 | 2026-08-12 |
| 2 | Bengkulu | 49 | 51 | M6.9 | 2026-06-20 |
| 3 | Jayapura | 34 | 35 | M5.6 | 2026-03-28 |
| 4 | Wamena | 33 | 34 | M6.3 | 2026-09-02 |
| 5 | Mataram | 24 | 40 | M6.9 | 2026-12-08 |

An active day has at least one M5+ earthquake no deeper than 70 km within 150 km. Counting days keeps one large earthquake and its aftershocks from dominating the ranking. The radius matters. Sofifi leads at 150 and 200 km but falls to rank 8 at 100 km, where Bengkulu leads. The same four capitals stay on top when earthquakes with a default depth are left out, again with Bengkulu first. [All 38 capitals](reports/site_exposure.csv)

### Trend

![M5+ earthquakes in the previous 30 days, 2017 to 2026](reports/figures/quake_trend.png)

The latest 12 months had 389 M5+ earthquakes, against 179 in the 12 months before. Three months, April, June and August 2026, hold 195 of them. Active days rose less, 184 against 132, which points to a few large sequences more than a general rise. [By year](reports/quake_years.csv)

### Two agencies, two magnitudes

USGS also recorded all 21 BMKG earthquakes in this project. BMKG's magnitude was higher in 16 of 21 cases, by a median of 0.2. The widest gap was the 18 December earthquake, M6.8 at BMKG and M5.9 at USGS. An alert threshold should name its agency. [Side by side](reports/bmkg_vs_usgs.csv)

### Recent earthquakes near sites

The collector kept BMKG coordinates for 15 of the 21 earthquakes. Of those 15, 2 were within 150 km of a capital and no deeper than 70 km. The strongest, M6.8 on 18 December, was 244 km from the nearest capital. [Distances](reports/bmkg_near_sites.csv)

### News screening

On 22 December the funnel was 50 → 9 → 3: headlines collected, headlines matching the hazard keywords, and items selected for the register. Read it as a description of one day, not as a test of the filter: the keyword list contains words from that day's own headlines, such as "desa hilang" and "sabotase".

Two AI raters labelled all 50 headlines separately:

| Label | Same label | Cohen's kappa (95% interval) |
|---|---:|---:|
| Category | 42 of 50 | 0.80 (0.66 to 0.92) |
| Impact, 1 to 5 | 38 of 50 | 0.60 (0.38 to 0.79), linear weights |

Kappa removes the agreement expected by chance. Most impact disagreements were between scores 1 and 2. This measures consistency between two AI raters. It does not show that either is right, and no human rated the sample. [Disagreements](reports/rating_disagreements.csv)

![Label counts for the two AI raters by category and impact](reports/figures/rater_matrix.png)

### Data quality

| Check | Rows |
|---|---:|
| Register: same source link and time twice | 0 of 18 |
| Register: news still waiting for confirmation | 3 of 3 |
| Register: news without a specific region | 1 of 3 |
| Headlines: same link twice | 0 of 50 |
| Headlines: video pages, no article text | 12 of 50 |
| BMKG: no coordinates kept (collected before 28 Dec 2026) | 6 of 21 |
| BMKG: no USGS event within 60 seconds | 0 of 21 |
| USGS: missing time, position, depth or magnitude | 0 of 9,888 |
| USGS: depth is exactly 10 or 35 km, often a default value | 3,471 of 9,888 |

## Data

| Source | Used for | Terms |
|---|---|---|
| [USGS ComCat](https://doi.org/10.5066/F7MS3QZH), 9,888 earthquakes of M4.5+ | Exposure and trend | [Public domain](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits), credit requested. Query and retrieval time in [usgs_quakes.json](data/usgs_quakes.json) |
| [BMKG](https://www.bmkg.go.id/data/gempabumi), latest 15 M5+ earthquakes | Register, agency comparison | Source: BMKG. [Terms](https://www.bmkg.go.id/ketentuan-penggunaan) require attribution and written permission for commercial use |
| [ANTARA RSS](https://www.antaranews.com/rss/terkini.xml), 50 headlines and links | Register, rating audit | Headlines belong to ANTARA. [Terms](https://www.antaranews.com/ketentuan-penggunaan) limit sharing to personal, non-commercial use. No article text is stored, and newly collected headlines stay on the local machine |
| Wikidata, 38 provincial capitals | Stand-in sites | CC0 |
| Natural Earth 1:50m | Map | Public domain |

The capitals stand in for company sites. Replace [data/sites.csv](data/sites.csv) with real locations and rerun to get your own ranking.

The USGS history is separate from [the register](data/incidents.csv), which holds only the 3 news items and 15 BMKG earthquakes reviewed for the brief.

## How it works

~~~mermaid
flowchart LR
    A[ANTARA headlines] --> C[collect.py]
    B[BMKG earthquakes] --> C
    C --> I[Inbox] --> P[Person reviews<br>and scores] --> R[Register]
    R --> V[validate.py]
    U[USGS, ten years] --> Q[SQLite and SQL]
    S[Site list] --> Q
    V --> Q --> O[Reports and charts]
    V --> W[Word brief]
    S --> W
    V --> E[Excel dashboard]
~~~

- **A person decides.** Code collects and filters. It never writes a fact, a score or a recommendation about a news item.
- **A failed source is not a quiet day.** Each source is collected separately. If one fails, the other is still saved, the gap goes to `data/collection_log.csv` and the run ends with an error.
- **Bad rows stop the build.** `validate.py` rejects missing fields, unknown categories, wrong dates, links outside the two sources and duplicates.
- **History stays apart.** USGS data feeds the exposure analysis only and is never copied into the register.

## Limitations

- **There is one news edition, so there is no news trend.** The RSS feed carries only the latest headlines and I did not reconstruct older ones. Each run of the collector now extends a headline archive and a BMKG earthquake file.
- **Past earthquakes are not a forecast.** Ten years is short for seismic hazard, and the ranking ignores soil, buildings and tsunami risk. A count of M5+ earthquakes within 150 km shows activity, not shaking at the site. Use official hazard maps for design decisions.
- The map area includes parts of neighbouring countries, so the trend counts are for the region, not only Indonesia.
- Impact scores come from headlines and metadata. They describe potential disruption, not confirmed damage.

## Reproduce

You need Python 3.11 or later. The data is in the repository, so this works offline after installation and needs no API key. On Windows PowerShell:

~~~powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/analyze.py
.venv\Scripts\python src/charts.py
.venv\Scripts\python src/build_brief.py 2026-12-22
.venv\Scripts\python -m unittest discover -s tests -v
~~~

On macOS or Linux use `.venv/bin/python` instead. `src/analyze.py` loads the CSV files into SQLite, runs each file in `sql/` and writes the results to `reports/`. The database stays in `build/risk.db` for any SQLite client. Tests check that the reports are current and that the results quoted here match them.

**Daily run.** `src/collect.py` gathers new items with curl, a person selects and writes register rows, then `src/validate.py`, `src/dashboard.py` and `src/build_brief.py` produce the outputs. `src/dashboard.py` needs Windows with desktop Excel, because the workbook uses Power Query and a PivotTable. Refresh the history with `src/fetch_history.py`.

Working documents are in Indonesian: [SOP](docs/SOP.md), [data dictionary](docs/codebook.md) and [improvement log](docs/PDCA.md).
