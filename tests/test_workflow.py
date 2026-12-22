import sys
import unittest
from zipfile import ZipFile
from pathlib import Path

sys.path.insert(0, "src")
from validate import DB, validate, pd
from agreement import compare
from collect import parse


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
        news = b"<rss><channel><item><title>Banjir</title><link>https://www.antaranews.com/a</link><pubDate>Tue, 22 Dec 2026 20:00:00 GMT</pubDate><description>secret</description></item><item><title>Musik</title></item></channel></rss>"
        quake = '{"Infogempa":{"gempa":[{"DateTime":"2026-12-22T20:00:00Z","Wilayah":"X","Magnitude":"5","Kedalaman":"20 km"}]}}'
        data = parse(news,quake)
        self.assertEqual(list(data.tanggal),["2026-12-23"]*2)
        self.assertNotIn("secret",data.to_csv())

    def test_excel(self):
        with ZipFile("dashboard/risk_dashboard.xlsx") as z:
            self.assertIn("xl/pivotTables/pivotTable1.xml",z.namelist())
            self.assertIn(b"Mashup",z.read("xl/connections.xml"))
            self.assertNotIn(b't="e"',z.read("xl/worksheets/sheet1.xml"))
