"""Build the one-page Word brief from the register and the BMKG earthquake file.

    python src/build_brief.py              latest date in the register
    python src/build_brief.py 2026-12-22   that date, using nothing dated later
"""
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from analyze import bmkg_events, nearest_site
from validate import DB, WIB, validate

NAVY, TEAL = "173451", "086C67"
RADIUS_KM, MAX_DEPTH_KM = 150, 70  # same rule as sql/site_exposure.sql


def near_sites(events, date):
    """Earthquakes in the 7 days up to date, and the ones that call for a site check."""
    age = (pd.Timestamp(date) - pd.to_datetime(events.day_wib)).dt.days
    week = events[age.between(0, 6)]
    close = week[(week.nearest_km <= RADIUS_KM) & (week.depth_km <= MAX_DEPTH_KM)]
    return week, close.sort_values("nearest_km")


def site_summary(events, date):
    week, close = near_sites(events, date)
    head = (f"{len(close)} dari {len(week)} gempa M5+ dalam 7 hari terjadi dalam {RADIUS_KM} km "
            f"dari lokasi, dengan kedalaman maksimal {MAX_DEPTH_KM} km. ")
    parts = [f"M{q.magnitude} pada {q.day_wib}, {q.nearest_km:.0f} km dari {q.nearest_city}, "
             f"kedalaman {q.depth_km:.0f} km." for q in close.head(3).itertuples()]
    if len(close):
        parts.append("Minta kabar kondisi dari tim lokasi.")
    if missing := int(week.latitude.isna().sum()):
        parts.append(f"{missing} gempa tanpa koordinat belum diperiksa.")
    return head, " ".join(parts)


def add_line(doc, title, body="", size=12, before=0, color=TEAL):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.12
    for text, bold, c in [(title, True, color), (body, False, NAVY)]:
        r = p.add_run(text)
        r.bold = bold
        r.font.name = "Calibri"
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor.from_string(c)
    return p


def add_link(p, text, url):
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(10)
    run.underline = True
    run.font.color.rgb = RGBColor.from_string(TEAL)
    link.append(run._r)
    p._p.append(link)


def build(register, events, date=None, out=Path("briefs")):
    date = date or register.tanggal.max()
    register = register[register.tanggal <= date]
    today = register[register.tanggal == date].sort_values(["dampak", "waktu"], ascending=False)
    if today.empty:
        raise ValueError(f"Register has no rows for {date}")
    doc = Document()
    doc.core_properties.title = f"Intelijen risiko {date}"
    doc.core_properties.author = "Daily Risk Intelligence Brief"
    doc.core_properties.comments = ""
    doc.core_properties.created = doc.core_properties.modified = datetime.now()
    page = doc.sections[0]
    page.page_width, page.page_height = Cm(21), Cm(29.7)
    page.left_margin = page.right_margin = Cm(2)
    page.top_margin = page.bottom_margin = Cm(1.7)

    add_line(doc, f"INTELIJEN RISIKO     /     {date}     •     WIB", size=10)
    add_line(doc, "Prioritas operasional hari ini", size=23, color=NAVY)
    add_line(doc, f"{len(today)} catatan hari ini   /   "
                  f"{sum(today.verifikasi == 'Terbatas')} perlu konfirmasi   /   "
                  f"{sum(today.dampak >= 3)} berskor 3–5")
    for i, r in enumerate(today.head(3).itertuples(), 1):
        p = add_line(doc, f"0{i}    {r.lokasi}   ·   {r.kategori}   /   {r.dampak} dari 5     ",
                     size=14, before=8, color=NAVY)
        add_link(p, f"{r.sumber} ↗", r.url)
        add_line(doc, "Fakta   ", r.fakta)
        add_line(doc, "Penilaian   ", r.penilaian)
        add_line(doc, "Belum terverifikasi   ", r.belum_verifikasi)
        add_line(doc, "Rekomendasi   ", r.tindak_lanjut)
    if len(today) > 3:
        others = "; ".join(f"{r.lokasi} ({r.kategori}, {r.dampak} dari 5)"
                           for r in today.iloc[3:].itertuples())
        add_line(doc, "Catatan lain hari ini   ", others, before=8)

    add_line(doc, "Gempa di sekitar lokasi", size=14, before=8, color=NAVY)
    add_line(doc, *site_summary(events, date))
    age = (pd.Timestamp(date) - pd.to_datetime(register[register.sumber == "BMKG"].tanggal)).dt.days
    add_line(doc, f"{sum(age < 7)} catatan gempa dalam 7 hari terakhir, dibanding "
                  f"{sum(age.between(7, 13))} pada 7 hari sebelumnya. ",
             "Hitungan mengikuti cakupan feed BMKG.")
    page.footer.paragraphs[0].text = ("Lokasi memakai ibu kota provinsi sebagai contoh. "
                                      "Sumber: ANTARA dan BMKG.")
    path = Path(out) / f"{date}.docx"
    doc.save(path)
    return path


if __name__ == "__main__":
    rows = validate(pd.read_csv(DB))
    located = nearest_site(bmkg_events(rows), pd.read_csv("data/sites.csv"))
    saved = build(rows, located, *sys.argv[1:2])
    print(saved)
    if saved.stem != datetime.now(WIB).date().isoformat():
        print("Note: this is not today's date. Do not circulate it as a new edition.")
