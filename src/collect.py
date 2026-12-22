import json
import re
import subprocess
from email.utils import parsedate_to_datetime
import feedparser
from validate import DB, FIELDS, WIB, datetime, pd

NEWS = "https://www.antaranews.com/rss/terkini.xml"
QUAKE = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"
PATTERN = r"banjir|gempa|longsor|kebakaran|jembatan|kendaraan|pompa|pengamanan|penumpang|desa hilang|kecelakaan|gangguan|evakuasi|cuaca|amankan|sabotase"


def parse(news, quake):
    articles = feedparser.parse(news).entries
    events = json.loads(quake)["Infogempa"]["gempa"]
    if not articles or not events:
        raise ValueError("Feed kosong")
    rows = []
    for a in articles:
        if re.search(PATTERN,a.title,re.I):
            rows.append((parsedate_to_datetime(a.published), "ANTARA", a.title, a.link, ""))
    for q in events:
        rows.append((datetime.fromisoformat(q["DateTime"]), "BMKG",
                     f"Gempa M{q['Magnitude']} | {q['Wilayah']} | {q['Kedalaman']}", QUAKE, q["Wilayah"]))
    result = []
    for dt, source, title, url, place in rows:
        t = dt.astimezone(WIB)
        result.append(dict(tanggal=t.date().isoformat(), waktu=t.isoformat(), sumber=source,
                           judul=title,url=url,lokasi=place,keandalan="Primer" if source=="BMKG" else "Sekunder"))
    return pd.DataFrame(result,columns=FIELDS)


def collect():
    def fetch(url):
        return subprocess.check_output(["curl","-fsSL","--retry","2","--max-time","30",url])
    new = parse(fetch(NEWS),fetch(QUAKE))
    old = pd.read_csv(DB) if DB.exists() else new.iloc[:0]
    def keys(d):
        return d.url.where(d.sumber=="ANTARA",d.waktu)
    new = new[~keys(new).isin(keys(old)) & ~keys(new).duplicated()]
    path = datetime.now(WIB).strftime("data/inbox-%Y%m%d-%H%M%S.csv")
    new.to_csv(path,index=False,mode="x",encoding="utf-8-sig")
    print(path,len(new))


if __name__ == "__main__":
    collect()

