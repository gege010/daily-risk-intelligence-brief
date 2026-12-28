import json
import re
import subprocess
from email.utils import parsedate_to_datetime
import feedparser
from validate import DB, FIELDS, WIB, Path, datetime, pd, timezone

NEWS = "https://www.antaranews.com/rss/terkini.xml"
QUAKE = "https://www.bmkg.go.id/publik/gempa/m5"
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


def headlines(news):
    """Every headline in the feed, including those the keyword filter rejects."""
    return pd.DataFrame([dict(url=a.link, waktu=parsedate_to_datetime(a.published).isoformat(),
                              judul=a.title, lolos_filter=int(bool(re.search(PATTERN, a.title, re.I))))
                         for a in feedparser.parse(news).entries])


def quakes(quake):
    rows = []
    for q in json.loads(quake)["Infogempa"]["gempa"]:
        lat, lon = map(float, q["Coordinates"].split(","))
        t = datetime.fromisoformat(q["DateTime"]).astimezone(timezone.utc)
        rows.append(dict(time_utc=t.strftime("%Y-%m-%dT%H:%M:%SZ"), latitude=lat, longitude=lon,
                         depth_km=int(q["Kedalaman"].split()[0]), magnitude=float(q["Magnitude"]),
                         area=q["Wilayah"]))
    return pd.DataFrame(rows)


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


def collect():
    def fetch(url):
        return subprocess.check_output(["curl","-fsSL","--retry","2","--max-time","30",url])
    news, quake = fetch(NEWS), fetch(QUAKE)
    new = parse(news, quake)
    print("Arsip judul (lokal)", accumulate("data/headlines_archive.csv", headlines(news), "url"))
    print("Arsip gempa BMKG", accumulate("data/bmkg_quakes.csv", quakes(quake), "time_utc"))
    old = pd.read_csv(DB) if DB.exists() else new.iloc[:0]
    def keys(d):
        return d.url.where(d.sumber=="ANTARA",d.waktu)
    new = new[~keys(new).isin(keys(old)) & ~keys(new).duplicated()]
    path = datetime.now(WIB).strftime("data/inbox-%Y%m%d-%H%M%S.csv")
    new.to_csv(path,index=False,mode="x",encoding="utf-8-sig")
    print(path,len(new))


if __name__ == "__main__":
    collect()

