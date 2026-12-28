# Results and methods

Each result comes from a query in [sql](../sql) and is saved in [reports](../reports).

## Earthquake exposure

| Rank | Capital | Active days | Earthquakes | Strongest | Latest |
|---:|---|---:|---:|---:|---|
| 1 | Sofifi | 54 | 74 | M6.3 | 2026-08-12 |
| 2 | Bengkulu | 49 | 51 | M6.9 | 2026-06-20 |
| 3 | Jayapura | 34 | 35 | M5.6 | 2026-03-28 |
| 4 | Wamena | 33 | 34 | M6.3 | 2026-09-02 |
| 5 | Mataram | 24 | 40 | M6.9 | 2026-12-08 |

An active day has at least one M5+ earthquake, no deeper than 70 km, within 150 km of the capital. I count days because aftershocks come in clusters: Mataram had 40 earthquakes on 24 days. Distances use the haversine formula. An M5 earthquake 150 km away may hardly be felt, so this measures activity in the area, not shaking at the site.

USGS often enters exactly 10 or 35 km when it cannot measure the depth. Without those earthquakes the same four capitals stay on top, with Bengkulu first. [All 38 capitals](../reports/site_exposure.csv)

## Is there more activity than usual?

![M5+ earthquakes in the previous 30 days, 2017 to 2026](../reports/figures/quake_trend.png)

A little. There were 29 M5+ earthquakes in the 30 days to 27 December 2026, against a median of 16. On 90% of days in the ten years the count was the same or lower.

The latest 12 months had 389 M5+ earthquakes, against 179 in the 12 months before. April, June and August 2026 hold 195 of them. Days with an earthquake rose less, 184 against 132, so most of the increase comes from a few long sequences. The area includes parts of neighbouring countries. [By year](../reports/quake_years.csv)

## Earthquakes near a site

The brief flags a BMKG earthquake when it is within 150 km of the closest site and no deeper than 70 km. The flag means "ask the team there". It does not mean that there was damage.

There are coordinates for 15 of the 21 earthquakes. Of those 15, 2 were within 150 km and shallow enough. The strongest, M6.8 on 18 December, was 244 km from the nearest capital. [Distances](../reports/bmkg_near_sites.csv)

## BMKG and USGS

The two agencies number earthquakes differently, so I paired those less than 60 seconds apart. USGS recorded all 21 BMKG earthquakes. BMKG's magnitude was higher in 16 of 21 cases, by a median of 0.2. The widest gap was on 18 December, M6.8 at BMKG and M5.9 at USGS. An alert threshold should say which agency it uses. [Side by side](../reports/bmkg_vs_usgs.csv)

## News

On 22 December, 50 headlines were collected, 9 matched the keywords and 3 were selected. The keywords include words from that day's own headlines, such as "desa hilang" and "sabotase", so this does not show how good the filter is.

Two AI raters, working separately, gave all 50 headlines a category and an impact score:

| Label | Same label | Cohen's kappa (95% interval) |
|---|---:|---:|
| Category | 42 of 50 | 0.80 (0.66 to 0.92) |
| Impact, 1 to 5 | 38 of 50 | 0.60 (0.38 to 0.79) |

Kappa is agreement beyond chance: 0 is no better than chance, 1 is full agreement. For impact it is linearly weighted, so a gap of two points counts double a gap of one. The intervals come from resampling the headlines 2,000 times. No human rated them, so this shows how consistent the raters are, not whether they are right. [Disagreements](../reports/rating_disagreements.csv)

![Label counts for the two AI raters by category and impact](../reports/figures/rater_matrix.png)

## Data quality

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

## Data sources

| Source | Used for | Terms |
|---|---|---|
| [USGS ComCat](https://doi.org/10.5066/F7MS3QZH), 9,888 earthquakes of M4.5+ | Exposure and trend | [Public domain](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits), credit requested. The query is in [usgs_quakes.json](../data/usgs_quakes.json) |
| [BMKG](https://www.bmkg.go.id/data/gempabumi), latest 15 M5+ earthquakes | Register, brief, agency comparison | [Terms](https://www.bmkg.go.id/ketentuan-penggunaan) ask for credit, and written permission for commercial use |
| [ANTARA RSS](https://www.antaranews.com/rss/terkini.xml), 50 headlines and links | Register, rating audit | [Terms](https://www.antaranews.com/ketentuan-penggunaan) limit sharing to personal, non-commercial use. No article text is stored, and newly collected headlines stay on the local machine |
| Wikidata | 38 provincial capitals | CC0 |
| Natural Earth 1:50m | Map | Public domain |

The register holds the 3 news items and 15 BMKG earthquakes reviewed for the brief. The USGS history is kept in its own file.
