"""Download ten years of earthquakes around Indonesia from the USGS catalogue.

    python src/fetch_history.py            up to the start of today (WIB)
    python src/fetch_history.py 2026-12-28 up to the start of that day

This history is a separate source. It is never mixed into data/incidents.csv.
"""
import io
import json
import subprocess
import sys
from datetime import datetime, timezone
from urllib.parse import urlencode

import pandas as pd

from validate import WIB

API = "https://earthquake.usgs.gov/fdsnws/event/1/query?"
BOX = dict(minlatitude=-11.5, maxlatitude=6.5, minlongitude=94.5, maxlongitude=141.5)


def fetch(end):
    end = pd.Timestamp(end, tz=WIB)
    start = end - pd.DateOffset(years=10)
    query = dict(format="csv", orderby="time-asc", minmagnitude=4.5, **BOX,
                 starttime=start.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S"),
                 endtime=end.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S"))
    url = API + urlencode(query)
    raw = subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "120", url])
    d = pd.read_csv(io.BytesIO(raw))
    d = d[(d.type == "earthquake") & (d.status == "reviewed")]
    if d.empty or d.id.duplicated().any():
        raise ValueError("USGS response is empty or has duplicate events")
    d = d.rename(columns={"id": "event_id", "time": "time_utc", "depth": "depth_km",
                          "mag": "magnitude", "magType": "magnitude_type"})
    d["time_utc"] = pd.to_datetime(d.time_utc).dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    columns = ["event_id", "time_utc", "latitude", "longitude", "depth_km",
               "magnitude", "magnitude_type", "place"]
    d[columns].to_csv("data/usgs_quakes.csv", index=False, lineterminator="\n")
    meta = dict(source="U.S. Geological Survey, ANSS Comprehensive Earthquake Catalog",
                doi="https://doi.org/10.5066/F7MS3QZH", url=url, rows=len(d),
                first_day=start.date().isoformat(),
                last_day=(end - pd.Timedelta(days=1)).date().isoformat(),
                retrieved_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    with open("data/usgs_quakes.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(len(d), "earthquakes")


if __name__ == "__main__":
    fetch(sys.argv[1] if len(sys.argv) > 1 else datetime.now(WIB).date().isoformat())
