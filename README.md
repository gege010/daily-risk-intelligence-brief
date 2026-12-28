# Daily Risk Intelligence Brief

An operations manager with sites across Indonesia has two questions each morning. Did anything happen that affects a site today, and which sites need the most preparation? This project answers the first with a one-page brief from public feeds, and the second with ten years of earthquake records queried in SQL.

[Bahasa Indonesia](README.id.md) · [Methods in plain language](docs/METHODS.md) · [SQL queries](sql) · [Brief, 22 Dec 2026](briefs/2026-12-22.docx) · [Excel dashboard](dashboard/risk_dashboard.xlsx)

![Map of shallow M5+ earthquakes over ten years with the ten most exposed provincial capitals ranked](reports/figures/exposure_map.png)

## What the manager should do

1. **Start earthquake readiness checks in Sofifi, Bengkulu, Jayapura and Wamena.** Each had more than 30 days with a shallow M5+ earthquake within 150 km in ten years. By contrast, 13 of the 38 capitals had none.
2. **Watch, but do not escalate on the current count.** There were 29 M5+ earthquakes in the 30 days to 27 December 2026, against a median of 16. That is above usual, yet 90% of days in the past ten years were at or below this level, so it is not extreme.
3. **Confirm three news items from 22 December with local teams.** They cover holiday traffic leaving Jakarta, the relocation of 29 lost villages and guarded pump stations in West Jakarta. All three come from news reports only.
4. **Keep a person in charge of impact scores.** Two AI raters agreed only moderately on impact, so a score alone should not trigger an escalation.

## Findings

### Exposure

| Rank | Capital | Active days | Earthquakes | Strongest | Latest |
|---:|---|---:|---:|---:|---|
| 1 | Sofifi | 54 | 74 | M6.3 | 2026-08-12 |
| 2 | Bengkulu | 49 | 51 | M6.9 | 2026-06-20 |
| 3 | Jayapura | 34 | 35 | M5.6 | 2026-03-28 |
| 4 | Wamena | 33 | 34 | M6.3 | 2026-09-02 |
| 5 | Mataram | 24 | 40 | M6.9 | 2026-12-08 |

An active day has at least one M5+ earthquake no deeper than 70 km within 150 km. Counting days keeps one large earthquake and its aftershocks from dominating the ranking. The radius matters: Sofifi also leads at 200 km, while Bengkulu leads at 100 km. [All 38 capitals](reports/site_exposure.csv)

### Trend

![M5+ earthquakes in the previous 30 days, 2017 to 2026](reports/figures/quake_trend.png)

The latest 12 months had 389 M5+ earthquakes, against 179 in the 12 months before. Three months, April, June and August 2026, hold 195 of them. Active days rose less, 184 against 132, which points to a few large sequences more than a general rise. [By year](reports/quake_years.csv)

### Two agencies, two magnitudes

USGS also recorded all 21 BMKG earthquakes in this project. BMKG's magnitude was higher in 16 of 21 cases, by a median of 0.2. The widest gap was the 18 December earthquake, M6.8 at BMKG and M5.9 at USGS. An alert threshold should name its agency. [Side by side](reports/bmkg_vs_usgs.csv)

### News screening

On 22 December the funnel was 50 → 9 → 3: headlines collected, headlines matching the hazard keywords, and items selected for the register.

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

## Limitations

- **There is one news edition, so there is no news trend.** The RSS feed carries only the latest headlines and I did not reconstruct older ones. Each run of the collector now extends a headline archive and a BMKG earthquake file.
- **Past earthquakes are not a forecast.** Ten years is short for seismic hazard, and the ranking ignores soil, buildings and tsunami risk. Use official hazard maps for design decisions.
- The map area includes parts of neighbouring countries, so the trend counts are for the region, not only Indonesia.
- Impact scores come from headlines and metadata. They describe potential disruption, not confirmed damage.

## Reproduce

Python 3.11 and curl. On Windows PowerShell:

~~~powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/analyze.py
.venv\Scripts\python src/charts.py
.venv\Scripts\python -m unittest discover -s tests -v
~~~

On macOS or Linux use `.venv/bin/python` instead. `src/analyze.py` loads the CSV files into SQLite, runs each file in `sql/` and writes the results to `reports/`. The database stays in `build/risk.db` for any SQLite client. Tests check that the reports are current and that the results quoted here match them.

**Daily run.** `src/collect.py` gathers new items, a person selects and writes register rows, then `src/validate.py`, `src/dashboard.py` and `src/build_brief.py` produce the outputs. `src/dashboard.py` needs Windows with desktop Excel, because the workbook uses Power Query and a PivotTable. Refresh the history with `src/fetch_history.py`.

Working documents are in Indonesian: [SOP](docs/SOP.md), [data dictionary](docs/codebook.md) and [improvement log](docs/PDCA.md).
