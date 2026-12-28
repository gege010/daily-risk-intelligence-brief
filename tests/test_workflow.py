import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from zipfile import ZipFile

from docx import Document

sys.path.insert(0, "src")
from validate import DB, validate, pd
from agreement import compare
from analyze import bmkg_events, nearest_site
from build_brief import build, near_sites
from collect import collect, headlines

NEWS_FEED = b"""<rss><channel>
<item><title>Banjir</title><link>https://www.antaranews.com/a</link>
<pubDate>Tue, 22 Dec 2026 20:00:00 GMT</pubDate><description>isi artikel</description></item>
<item><title>Musik</title></item></channel></rss>"""
QUAKE_FEED = (b'{"Infogempa":{"gempa":[{"DateTime":"2026-12-22T20:00:00+00:00","Wilayah":"X",'
              b'"Coordinates":"-3.12,127.17","Magnitude":"5.0","Kedalaman":"20 km"}]}}')


class Workflow(unittest.TestCase):
    def setUp(self):
        self.d = pd.read_csv(DB)

    def test_register(self):
        validate(self.d)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate(pd.concat([self.d,self.d.iloc[:1]]))

    def test_bad_values(self):
        for col,v in [("tanggal","2026-02-30"),("waktu","invalid"),("lokasi"," "),("dampak",6)]:
            with self.subTest(col=col), self.assertRaises(ValueError):
                validate(self.d.assign(**{col:v}))

    def test_labels(self):
        compare()

    def test_feed(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(self.run_collector(folder))
            data = pd.read_csv(next(Path(folder).glob("inbox-*.csv")))
            self.assertEqual(list(data.tanggal), ["2026-12-23"] * 2)
            self.assertNotIn("isi artikel", data.to_csv())

    def test_one_failed_source_keeps_the_other_and_logs_the_gap(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertFalse(self.run_collector(folder, broken="antaranews"))
            data = pd.read_csv(next(Path(folder).glob("inbox-*.csv")))
            self.assertEqual(list(data.sumber), ["BMKG"])
            log = pd.read_csv(Path(folder) / "collection_log.csv")
            self.assertEqual(list(log["items"]), [0, 1])
            self.assertIn("OSError", log.error[0])

    def test_no_inbox_when_both_sources_fail(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertFalse(self.run_collector(folder, broken="http"))
            self.assertEqual(list(Path(folder).glob("inbox-*.csv")), [])

    def run_collector(self, folder, broken=None):
        def fetch(url):
            if broken and broken in url:
                raise OSError("no connection")
            return NEWS_FEED if "antaranews" in url else QUAKE_FEED
        with redirect_stdout(StringIO()):
            return collect(fetch, Path(folder))

    def test_broken_items_are_skipped_and_counted(self):
        found, broken = headlines(NEWS_FEED)
        self.assertEqual((len(found), broken), (1, 1))  # "Musik" has no link or date
        with self.assertRaises(ValueError):
            headlines(b"<html>maintenance</html>")

    def test_brief(self):
        register = validate(self.d)
        events = nearest_site(bmkg_events(register), pd.read_csv("data/sites.csv"))
        with tempfile.TemporaryDirectory() as folder:
            text = "\n".join(p.text for p in
                             Document(build(register, events, "2026-12-22", Path(folder))).paragraphs)
        self.assertIn("1 dari 3 gempa", text)
        self.assertIn("134 km dari Bandar Lampung", text)
        self.assertIn("Catatan lain hari ini   87 km BaratDaya TANGGAMUS-LAMPUNG", text)
        week, _ = near_sites(events, "2026-12-22")
        self.assertLessEqual(week.day_wib.max(), "2026-12-22")
        with self.assertRaises(ValueError):
            build(register, events, "2026-12-23")

    def test_excel(self):
        with ZipFile("dashboard/risk_dashboard.xlsx") as z:
            self.assertIn("xl/pivotTables/pivotTable1.xml",z.namelist())
            self.assertIn(b"Mashup",z.read("xl/connections.xml"))
            self.assertNotIn(b't="e"',z.read("xl/worksheets/sheet1.xml"))
