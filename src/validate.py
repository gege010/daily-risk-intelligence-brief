"""Check the register before anything is built from it:  python src/validate.py"""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

WIB = timezone(timedelta(hours=7))
DB = Path("data/incidents.csv")
FIELDS = ["tanggal", "waktu", "lokasi", "kategori", "dampak", "keandalan", "verifikasi", "sumber",
          "judul", "url", "fakta", "penilaian", "belum_verifikasi", "tindak_lanjut"]
ALLOWED = {
    "kategori": ["Mobilitas", "Keamanan", "Gempa", "Ekonomi", "Tata kelola", "Teknologi", "Lainnya"],
    "dampak": ["1", "2", "3", "4", "5"],
    "sumber": ["ANTARA", "BMKG"],
    "keandalan": ["Primer", "Sekunder"],
    "verifikasi": ["Terbatas", "Terkonfirmasi"],
}
# BMKG moved its feed from data.bmkg.go.id to www.bmkg.go.id in 2026
LINKS = {"ANTARA": ("https://www.antaranews.com/",),
         "BMKG": ("https://data.bmkg.go.id/", "https://www.bmkg.go.id/")}


def validate(df):
    if df.empty or set(df) != set(FIELDS):
        raise ValueError("Register is empty or has the wrong columns")
    d = df.astype("string").fillna("").apply(lambda column: column.str.strip())
    if d.eq("").any().any():
        raise ValueError("Register has empty fields")
    for column, values in ALLOWED.items():
        if not d[column].isin(values).all():
            raise ValueError(f"Unknown value in {column}")
    for r in d.itertuples():
        time = datetime.fromisoformat(r.waktu)
        if time.tzinfo is None or time > datetime.now(WIB):
            raise ValueError(f"Time without a zone or in the future: {r.waktu}")
        if time.astimezone(WIB).date().isoformat() != r.tanggal:
            raise ValueError(f"tanggal does not match waktu: {r.waktu}")
        if not r.url.startswith(LINKS[r.sumber]):
            raise ValueError(f"Link is not from {r.sumber}: {r.url}")
    # Every BMKG row has the same link, so earthquakes are told apart by time
    key = d.url.str.split("?", regex=False).str[0].where(
        d.sumber == "ANTARA", pd.to_datetime(d.waktu, utc=True).astype(str))
    same_title = d.assign(judul=d.judul.str.lower()).duplicated(["tanggal", "judul"])
    if key.duplicated().any() or same_title.any():
        raise ValueError("Register has duplicates")
    return d.assign(dampak=d.dampak.astype(int))


if __name__ == "__main__":
    print(len(validate(pd.read_csv(DB))), "valid rows")
