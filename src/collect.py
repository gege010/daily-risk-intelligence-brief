"""Collect ANTARA headlines and BMKG earthquakes for today's review:  python src/collect.py

The two sources are independent. If one fails, the other is still saved, the gap is written to
data/collection_log.csv and the script exits with an error, so a failure never looks like a
quiet day.
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import feedparser
import pandas as pd

from validate import DB, FIELDS, WIB

NEWS = "https://www.antaranews.com/rss/terkini.xml"
QUAKE = "https://www.bmkg.go.id/publik/gempa/m5"
LOG = Path("data/collection_log.csv")
PATTERN = (r"banjir|gempa|longsor|kebakaran|jembatan|kendaraan|pompa|pengamanan|penumpang|"
           r"desa hilang|kecelakaan|gangguan|evakuasi|cuaca|amankan|sabotase")


def fetch(url):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "30", url])


def readable(items, convert, source):
    """Convert each item. Skip and count broken ones, but refuse a feed with nothing usable."""
    good, broken = [], 0
    for item in items:
        try:
            good.append(convert(item))
        except (AttributeError, IndexError, KeyError, TypeError, ValueError):
            broken += 1
    if not good:
        raise ValueError(f"{source}: no usable items, {broken} broken")
    return pd.DataFrame(good), broken


def headlines(news):
    """Every headline in the feed, including those the keyword filter rejects."""
    def convert(a):
        return dict(url=a.link, waktu=parsedate_to_datetime(a.published).isoformat(),
                    judul=a.title, lolos_filter=int(bool(re.search(PATTERN, a.title, re.I))))
    return readable(feedparser.parse(news).entries, convert, "ANTARA")


def quakes(quake):
    def convert(q):
        lat, lon = map(float, q["Coordinates"].split(","))
        t = datetime.fromisoformat(q["DateTime"]).astimezone(timezone.utc)
        return dict(time_utc=t.strftime("%Y-%m-%dT%H:%M:%SZ"), latitude=lat, longitude=lon,
                    depth_km=int(q["Kedalaman"].split()[0]), magnitude=float(q["Magnitude"]),
                    area=q["Wilayah"])
    return readable(json.loads(quake)["Infogempa"]["gempa"], convert, "BMKG")


def news_rows(d):
    """Headlines that pass the filter, as register rows for a person to complete."""
    return [dict(waktu=h.waktu, sumber="ANTARA", judul=h.judul, url=h.url, lokasi="",
                 keandalan="Sekunder") for h in d[d.lolos_filter == 1].itertuples()]


def quake_rows(d):
    return [dict(waktu=q.time_utc, sumber="BMKG", url=QUAKE, lokasi=q.area, keandalan="Primer",
                 judul=f"Gempa M{q.magnitude} | {q.area} | {q.depth_km} km")
            for q in d.itertuples()]


def inbox(rows, register):
    """Rows in register format, in WIB, without items the register already has."""
    d = pd.DataFrame(rows, columns=FIELDS)
    times = [datetime.fromisoformat(t).astimezone(WIB) for t in d.waktu]
    d = d.assign(tanggal=[t.date().isoformat() for t in times],
                 waktu=[t.isoformat() for t in times])

    def keys(x):
        return x.url.where(x.sumber == "ANTARA", x.waktu)
    return d[~keys(d).isin(keys(register)) & ~keys(d).duplicated()]


def accumulate(path, new, key):
    """Append rows whose key is not in the file yet, so each run extends the history."""
    path = Path(path)
    new = new.drop_duplicates(key).assign(
        collected_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if path.exists():
        old = pd.read_csv(path)
        new = pd.concat([old, new[~new[key].isin(old[key])]])
    new.sort_values(key).to_csv(path, index=False, lineterminator="\n")
    return len(new)


def log(entries, path):
    d = pd.DataFrame(entries)
    if path.exists():
        d = pd.concat([pd.read_csv(path), d])
    d.to_csv(path, index=False, lineterminator="\n")


def collect(fetch=fetch, data=Path("data")):
    """Return True when both sources were collected."""
    now = datetime.now(WIB)
    sources = [("ANTARA", NEWS, headlines, news_rows, "headlines_archive.csv", "url"),
               ("BMKG", QUAKE, quakes, quake_rows, "bmkg_quakes.csv", "time_utc")]
    rows, entries = [], []
    for name, url, read, to_rows, archive, key in sources:
        entry = dict(run_at=now.isoformat(timespec="seconds"), source=name, items=0, broken=0,
                     error="")
        try:
            found, entry["broken"] = read(fetch(url))
            accumulate(data / archive, found, key)
            rows += to_rows(found)
            entry["items"] = len(found)
        except (subprocess.CalledProcessError, OSError, KeyError, TypeError, ValueError) as e:
            entry["error"] = f"{type(e).__name__}: {e}"
        entries.append(entry)
        print(name, entry["error"] or f"{entry['items']} items, {entry['broken']} broken")
    log(entries, data / LOG.name)
    if rows:
        new = inbox(rows, pd.read_csv(DB))
        path = data / now.strftime("inbox-%Y%m%d-%H%M%S.csv")
        new.to_csv(path, index=False, mode="x", encoding="utf-8-sig")
        print(path, len(new), "new rows to review")
    return not any(e["error"] for e in entries)


if __name__ == "__main__":
    sys.exit(0 if collect() else "Coverage gap: at least one source failed, see "
             f"{LOG}. Do not read this as a day without incidents.")
