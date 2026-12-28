# Daily Risk Intelligence Brief

A one-page morning brief for an operations manager with sites across Indonesia. It covers news that could disrupt a site, recent earthquakes close to one, and what still needs confirming. Ten years of earthquake records, queried in SQL, show which sites should prepare first.

[Bahasa Indonesia](README.id.md) · [Results and methods](docs/analysis.md) · [Sample brief in Word](briefs/2026-12-22.docx) · [Excel dashboard](dashboard/risk_dashboard.xlsx)

## Which sites should prepare first?

![Map of shallow M5+ earthquakes, with the five most exposed provincial capitals at 100, 150 and 200 km. Bengkulu and Jayapura are in the top five each time.](reports/figures/exposure_map.png)

**Bengkulu and Jayapura.** I counted the days with a shallow M5+ earthquake near each of the 38 provincial capitals. Only these two are in the top five whether "near" means 100, 150 or 200 km. Sofifi has the most days at 150 km but falls to rank 8 at 100 km. Thirteen capitals had none within 150 km.

## What does the manager get?

<img src="reports/figures/brief_2026-12-22.png" alt="Word brief in Indonesian for 22 December 2026: three news items, each with the risk, what is uncertain and the action, then earthquakes near sites" width="520">

This is the edition for 22 December 2026, in Indonesian and rebuilt on 28 December to add the earthquake section. One of that week's three BMKG earthquakes was close to a site: M5.1, 134 km from Bandar Lampung.

## How it is made

1. `collect.py` downloads ANTARA headlines and BMKG earthquakes. If one source fails, it keeps the other and logs the gap.
2. A person chooses the items that matter and writes the facts, impact scores and actions into [the register](data/incidents.csv).
3. `validate.py` stops the build if the register has empty fields, wrong dates or duplicates.
4. `analyze.py` loads everything into SQLite and runs [the queries](sql).
5. `build_brief.py` writes the Word brief and `dashboard.py` the Excel dashboard.

The impact scores stay with a person for a reason. I had two AI raters score the same 50 headlines, and they gave the same impact score to only 38 of 50.

## Limits

- There is one edition so far, so it says nothing about news trends.
- The news filter uses words taken from that day's headlines. It has not been tested on another day.
- Provincial capitals stand in for company sites. Put real locations in [sites.csv](data/sites.csv) to get your own ranking.
- The ranking counts past earthquakes. It is not a forecast, and it ignores soil, buildings and tsunami risk.

## Run it

You need Python 3.11 or later. The data is included, so no API key is needed. On Windows PowerShell:

~~~powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/analyze.py
.venv\Scripts\python src/charts.py
.venv\Scripts\python src/build_brief.py 2026-12-22
.venv\Scripts\python -m unittest discover -s tests
~~~

On macOS or Linux use `.venv/bin/python`. The tests also check that the numbers on this page match the data. `dashboard.py` needs Windows with desktop Excel. The daily routine is in [the SOP](docs/SOP.md), in Indonesian.

## Data

Earthquake history: [USGS ComCat](https://doi.org/10.5066/F7MS3QZH), public domain. Recent earthquakes: [BMKG](https://www.bmkg.go.id/data/gempabumi). Headlines belong to [ANTARA](https://www.antaranews.com). Capitals: Wikidata. Map: Natural Earth. [Terms of use](docs/analysis.md#data-sources)
