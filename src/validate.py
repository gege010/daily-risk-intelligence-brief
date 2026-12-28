import pandas as pd
from datetime import datetime, timezone, timedelta
from pathlib import Path

WIB = timezone(timedelta(hours=7))
DB = Path("data/incidents.csv")
FIELDS = "tanggal waktu lokasi kategori dampak keandalan verifikasi sumber judul url fakta penilaian belum_verifikasi tindak_lanjut".split()


def validate(df):
    if df.empty or set(df) != set(FIELDS):
        raise ValueError("Skema salah atau data kosong")
    d = df.astype("string").fillna("").apply(lambda col: col.str.strip())
    if d.eq("").any().any():
        raise ValueError("Kolom wajib kosong")
    for k, choices in dict(kategori=["Mobilitas","Keamanan","Gempa","Ekonomi","Tata kelola","Teknologi","Lainnya"],
                           dampak=list("12345"), sumber=["ANTARA","BMKG"],
                           keandalan=["Primer","Sekunder"], verifikasi=["Terbatas","Terkonfirmasi"]).items():
        if not d[k].isin(choices).all():
            raise ValueError(k)
    for r in d.itertuples():
        t = datetime.fromisoformat(r.waktu)
        if t.tzinfo is None or t.astimezone(WIB).strftime("%Y-%m-%d") != r.tanggal or t > datetime.now(WIB):
            raise ValueError("Tanggal salah")
        # BMKG moved its feed from data.bmkg.go.id to www.bmkg.go.id in 2026.
        domains = ["www.antaranews.com"] if r.sumber == "ANTARA" else ["data.bmkg.go.id", "www.bmkg.go.id"]
        if not r.url.startswith(tuple(f"https://{domain}/" for domain in domains)):
            raise ValueError("URL sumber")
    key = d.url.str.split("?",regex=False).str[0].where(d.sumber=="ANTARA",pd.to_datetime(d.waktu,utc=True).astype(str))
    if key.duplicated().any() or d.assign(judul=d.judul.str.lower()).duplicated(["tanggal","judul"]).any():
        raise ValueError("Duplikat")
    return d.assign(dampak=d.dampak.astype(int))


if __name__ == "__main__":
    print(len(validate(pd.read_csv(DB))), "baris valid")
