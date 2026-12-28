import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal

sys.path.insert(0, "src")
from analyze import distance_km, kappa, run
from collect import accumulate, headlines, quakes

REPORTS = Path("reports")


def read(name):
    return pd.read_csv(REPORTS / f"{name}.csv")


def quoted_numbers():
    """Every result quoted in the README and docs/analysis.md, formatted from reports/."""
    sites = read("site_exposure")
    for s in sites.head(5).itertuples():
        yield (f"| {s.rank} | {s.city} | {s.active_days_150km} | {s.quakes_150km} | "
               f"M{s.strongest_150km} | {s.latest_150km} |")
    ranks = sites.set_index("city")[["rank", "rank_100km", "rank_200km"]]
    assert set(ranks[(ranks <= 5).all(axis=1)].index) == {"Bengkulu", "Jayapura"}
    assert ranks.loc["Bengkulu", "rank_100km"] == ranks.loc["Sofifi", "rank_200km"] == 1
    yield f"falls to rank {ranks.loc['Sofifi', 'rank_100km']} at 100 km"
    measured = sites.nlargest(4, "active_days_150km_measured_depth").city.tolist()
    assert measured[0] == "Bengkulu" and set(measured) == set(sites.city.head(4))
    yield f"each of the {len(sites)} provincial capitals"
    assert (sites.active_days_150km == 0).sum() == 13
    yield "Thirteen capitals had none within 150 km"
    trend = read("quake_trend").iloc[29:]
    last, median = trend.last_30_days.iloc[-1], trend.last_30_days.median()
    yield f"{last} M5+ earthquakes in the 30 days to 27 December 2026, against a median of {median:.0f}"
    yield f"On {(trend.last_30_days <= last).mean():.0%} of days"
    years = read("quake_years")
    yield f"{years.quakes.iloc[-1]} M5+ earthquakes, against {years.quakes.iloc[-2]}"
    yield f"{years.active_days.iloc[-1]} against {years.active_days.iloc[-2]}"
    monthly = read("quake_trend").assign(month=lambda d: d.day.str[:7]).groupby("month").quakes.sum()
    yield f"{monthly[['2026-04', '2026-06', '2026-08']].sum()} of them"
    for r in read("agreement").itertuples():
        yield f"{r.same_label} of {r.headlines}"
        yield f"{r.kappa:.2f} ({r.low:.2f} to {r.high:.2f})"
    yield f"same impact score to only {read('agreement').same_label[1]} of 50"
    pairs = read("bmkg_vs_usgs")
    yield f"all {pairs.usgs_event_id.notna().sum()} BMKG earthquakes"
    yield f"higher in {(pairs.magnitude_gap > 0).sum()} of {len(pairs)}"
    yield f"a median of {pairs.magnitude_gap.median():.1f}"
    top = pairs.loc[pairs.magnitude_gap.idxmax()]
    yield f"M{top.bmkg_magnitude} at BMKG and M{top.usgs_magnitude} at USGS"
    near = read("bmkg_near_sites")
    yield (f"for {len(near)} of the {len(pairs)} earthquakes. Of those {len(near)}, "
           f"{near.check_site.sum()} were within 150 km and shallow enough")
    assert near.nearest_city[near.day_wib == "2026-12-22"].tolist() == ["Bandar Lampung"]
    yield f"M5.1, {near.nearest_km[near.day_wib == '2026-12-22'].item():.0f} km from Bandar Lampung"
    top = near.loc[near.magnitude.idxmax()]
    yield f"M{top.magnitude} on 18 December, was {top.nearest_km:.0f} km from the nearest capital"
    yield "{} headlines were collected, {} matched the keywords and {} were selected".format(
        *read("news_funnel").headlines)
    for r in read("data_quality").itertuples():
        yield f"| {r.check_name} | {r.found:,} of {r.checked:,} |"
    yield f"{json.loads(Path('data/usgs_quakes.json').read_text('utf-8'))['rows']:,} earthquakes"


class Analysis(unittest.TestCase):
    def test_kappa_hand_example(self):
        # 2x2 table 20, 5, 10, 15: observed 0.7, expected 0.5, kappa 0.4
        a = ["x"] * 25 + ["y"] * 25
        b = ["x"] * 20 + ["y"] * 5 + ["x"] * 10 + ["y"] * 15
        self.assertAlmostEqual(kappa(a, b, ["x", "y"]), 0.4)
        self.assertAlmostEqual(kappa(a, a, ["x", "y"]), 1)

    def test_weighted_kappa_rewards_near_misses(self):
        a, near, far = [1, 1, 2, 3, 3], [1, 2, 2, 3, 3], [1, 3, 2, 3, 3]
        labels = [1, 2, 3]
        self.assertGreater(kappa(a, near, labels, True), kappa(a, far, labels, True))

    def test_distance(self):
        # One degree of latitude is about 111.2 km.
        self.assertAlmostEqual(distance_km(0, 100, 1, 100), 111.2, places=1)
        self.assertAlmostEqual(distance_km(-6, 106, -6, 106), 0)

    def test_reports_are_up_to_date(self):
        with tempfile.TemporaryDirectory() as folder:
            run(Path(folder) / "reports", str(Path(folder) / "risk.db"))
            for path in sorted((Path(folder) / "reports").glob("*.csv")):
                with self.subTest(path.name):
                    assert_frame_equal(pd.read_csv(path), read(path.stem))

    def test_twelve_month_periods_have_no_extra_day(self):
        quakes = pd.read_csv("data/usgs_quakes.csv").query("magnitude >= 5")
        day = (pd.to_datetime(quakes.time_utc) + pd.Timedelta(hours=7)).dt.strftime("%Y-%m-%d")
        for r in read("quake_years").itertuples():
            start = f"{int(r.year_ending[:4]) - 1}{r.year_ending[4:]}"
            self.assertEqual(r.quakes, ((day > start) & (day <= r.year_ending)).sum())

    def test_history_stays_out_of_the_register(self):
        self.assertEqual(set(pd.read_csv("data/incidents.csv").sumber), {"ANTARA", "BMKG"})
        self.assertFalse(pd.read_csv("data/usgs_quakes.csv").event_id.duplicated().any())

    def test_collection_accumulates_without_duplicates(self):
        feed = ('{"Infogempa":{"gempa":[{"DateTime":"2026-12-22T20:00:00+00:00","Wilayah":"X",'
                '"Coordinates":"-3.12,127.17","Magnitude":"5.2","Kedalaman":"10 km"}]}}')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "quakes.csv"
            self.assertEqual(accumulate(path, quakes(feed)[0], "time_utc"), 1)
            self.assertEqual(accumulate(path, quakes(feed)[0], "time_utc"), 1)
            self.assertEqual(accumulate(path, quakes(feed.replace("20:00", "21:00"))[0],
                                        "time_utc"), 2)
            self.assertEqual(pd.read_csv(path).latitude.tolist(), [-3.12, -3.12])

    def test_headline_archive_keeps_rejected_titles(self):
        news = (b"<rss><channel><item><title>Musik</title><link>https://www.antaranews.com/a</link>"
                b"<pubDate>Tue, 22 Dec 2026 20:00:00 GMT</pubDate></item></channel></rss>")
        self.assertEqual(headlines(news)[0].lolos_filter.tolist(), [0])

    def test_readme_numbers_match_reports(self):
        text = " ".join(" ".join(Path(name).read_text(encoding="utf-8").split())
                        for name in ["README.md", "docs/analysis.md"])
        for number in quoted_numbers():
            with self.subTest(number):
                self.assertIn(number, text)


if __name__ == "__main__":
    unittest.main()
