"""Load the CSV files into SQLite, run every query in sql/ and save results to reports/.

    python src/analyze.py

The database is written to build/risk.db, so the queries can also be run in any SQLite client.
"""
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from collect import PATTERN
from validate import DB, validate


CATEGORIES, IMPACTS = list("EGLMST"), [1, 2, 3, 4, 5]


def ratings(rater):
    """Labels one AI rater gave to the 50 headlines."""
    d = pd.read_csv(f"data/ratings_{rater}.csv").set_index("id").sort_index()
    if (list(d.index) != list(range(50)) or not d.kategori.isin(CATEGORIES).all()
            or not d.dampak.isin(IMPACTS).all()):
        raise ValueError(f"ratings_{rater}.csv needs one valid label for each of the 50 headlines")
    return d


def distance_km(lat1, lon1, lat2, lon2):
    """Great-circle distance (haversine)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def bmkg_events(register):
    """BMKG earthquakes from the register and from the accumulating feed file, once each."""
    old = register[register.sumber == "BMKG"]
    parts = old.judul.str.extract(r"Gempa M(?P<magnitude>[\d.]+) \| (?P<area>.+) \| "
                                  r"(?P<depth_km>\d+) km")
    parts["time_utc"] = pd.to_datetime(old.waktu, utc=True).dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    feed = pd.read_csv("data/bmkg_quakes.csv")
    both = pd.concat([feed, parts]).drop_duplicates("time_utc").sort_values("time_utc")
    columns = ["time_utc", "latitude", "longitude", "depth_km", "magnitude", "area"]
    return both[columns].astype({"depth_km": float, "magnitude": float}).reset_index(drop=True)


def nearest_site(events, sites):
    """Add the closest site, its distance and the WIB date to each earthquake."""
    located = events[events.latitude.notna()]
    km = distance_km(located.latitude.to_numpy()[:, None], located.longitude.to_numpy()[:, None],
                     sites.latitude.to_numpy(), sites.longitude.to_numpy())
    day = pd.to_datetime(events.time_utc) + pd.Timedelta(hours=7)
    nearest = pd.DataFrame({"nearest_city": sites.city.to_numpy()[km.argmin(axis=1)],
                            "nearest_km": km.min(axis=1).round(1)}, index=located.index)
    return events.assign(day_wib=day.dt.strftime("%Y-%m-%d")).join(nearest)


def load(db):
    register = validate(pd.read_csv(DB))
    quakes = pd.read_csv("data/usgs_quakes.csv")
    quakes["day_wib"] = (pd.to_datetime(quakes.time_utc) + pd.Timedelta(hours=7)
                         ).dt.strftime("%Y-%m-%d")
    sites = pd.read_csv("data/sites.csv")
    pairs = sites.merge(quakes, how="cross", suffixes=("_site", "_quake"))
    pairs["km"] = distance_km(pairs.latitude_site, pairs.longitude_site,
                              pairs.latitude_quake, pairs.longitude_quake).round(1)
    titles = pd.read_csv("data/headlines.csv")
    titles["passed_filter"] = titles.judul.str.contains(PATTERN, case=False).astype(int)
    tables = {
        "register": register, "quakes": quakes, "sites": sites, "headlines": titles,
        "bmkg": nearest_site(bmkg_events(register), sites),
        "site_quakes": pairs.loc[pairs.km <= 200, ["city", "event_id", "km"]],
        "ratings_a": ratings("a").reset_index(), "ratings_b": ratings("b").reset_index(),
        "period": pd.DataFrame([json.loads(Path("data/usgs_quakes.json").read_text("utf-8"))])[
            ["first_day", "last_day"]],
    }
    for name, table in tables.items():
        table.to_sql(name, db, index=False, if_exists="replace")


def kappa(a, b, labels, weighted=False):
    """Cohen's kappa: agreement beyond what chance would give.

    With weighted=True, scores two steps apart count as twice the disagreement of one step.
    """
    a, b = pd.Series(a).map(labels.index).to_numpy(), pd.Series(b).map(labels.index).to_numpy()
    cost = np.abs(np.subtract.outer(range(len(labels)), range(len(labels))))
    if not weighted:
        cost = (cost > 0).astype(int)
    expected = cost[np.ix_(a, b)].mean()  # every rating of A paired with every rating of B
    return 1 - cost[a, b].mean() / expected


def agreement(reps=2000):
    a, b = ratings("a"), ratings("b")
    rng = np.random.default_rng(42)
    rows = []
    for column, labels, weighted in [("kategori", CATEGORIES, False),
                                     ("dampak", IMPACTS, True)]:
        x, y = a[column].to_numpy(), b[column].to_numpy()
        draws = [kappa(x[i], y[i], labels, weighted)
                 for i in (rng.integers(len(x), size=len(x)) for _ in range(reps))]
        low, high = np.quantile(draws, [.025, .975])
        rows.append([column, "linear weighted" if weighted else "unweighted", len(x),
                     int((x == y).sum()), kappa(x, y, labels, weighted), low, high])
    return pd.DataFrame(rows, columns=["rating", "kappa_type", "headlines", "same_label",
                                       "kappa", "low", "high"])


def run(out=Path("reports"), database="build/risk.db"):
    Path(database).parent.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    db = sqlite3.connect(database)
    try:
        load(db)
        for path in sorted(Path("sql").glob("*.sql")):
            result = pd.read_sql_query(path.read_text("utf-8"), db)
            result.to_csv(out / f"{path.stem}.csv", index=False, lineterminator="\n")
        db.commit()
    finally:
        db.close()
    agreement().round(4).to_csv(out / "agreement.csv", index=False, lineterminator="\n")


if __name__ == "__main__":
    run()
