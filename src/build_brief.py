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

RADIUS_KM, MAX_DEPTH_KM = 150, 70  # same rule as sql/site_exposure.sql
INK = RGBColor(0x17, 0x34, 0x51)
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
          "Oktober", "November", "Desember"]


def long_date(day):
    d = pd.Timestamp(day)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def near_sites(events, date):
    """Earthquakes in the 7 days up to date, and the ones that call for a site check."""
    age = (pd.Timestamp(date) - pd.to_datetime(events.day_wib)).dt.days
    week = events[age.between(0, 6)]
    close = week[(week.nearest_km <= RADIUS_KM) & (week.depth_km <= MAX_DEPTH_KM)]
    return week, close.sort_values("nearest_km")


def quake_text(register, events, date):
    week, close = near_sites(events, date)
    text = (f"Dari {len(week)} gempa M5 ke atas dalam 7 hari, {len(close)} terjadi dalam "
            f"{RADIUS_KM} km dari lokasi pada kedalaman paling dalam {MAX_DEPTH_KM} km.")
    for q in close.itertuples():
        text += (f" Gempa M{q.magnitude} pada {long_date(q.day_wib)} berjarak {q.nearest_km:.0f} km "
                 f"dari {q.nearest_city}. Tanyakan kondisi ke tim di sana.")
    if missing := week.latitude.isna().sum():
        text += f" {missing} gempa tidak punya koordinat, jadi jaraknya belum dihitung."
    age = (pd.Timestamp(date) - pd.to_datetime(register[register.sumber == "BMKG"].tanggal)).dt.days
    return text + f" Pekan sebelumnya tercatat {sum(age.between(7, 13))} gempa."


def add_text(doc, label, text):
    p = doc.add_paragraph()
    if label:
        p.add_run(f"{label}: ").bold = True
    p.add_run(text)
    return p


def add_link(p, text, url):
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = p.add_run(text)
    run.underline = True
    link.append(run._r)
    p._p.append(link)


def new_document(date):
    doc = Document()
    doc.core_properties.title = f"Brief risiko {date}"
    doc.core_properties.author = "Daily Risk Intelligence Brief"
    doc.core_properties.comments = ""
    doc.core_properties.created = doc.core_properties.modified = datetime.now()
    page = doc.sections[0]
    page.page_width, page.page_height = Cm(21), Cm(29.7)
    page.left_margin = page.right_margin = Cm(2.3)
    page.top_margin = page.bottom_margin = Cm(2)
    for name, size, before, after in [("Normal", 11, 0, 4), ("Heading 1", 20, 0, 2),
                                      ("Heading 2", 13, 12, 3)]:
        style = doc.styles[name]
        style.font.name, style.font.size = "Calibri", Pt(size)
        style.element.rPr.rFonts.attrib.pop(qn("w:asciiTheme"), None)
        style.element.rPr.rFonts.attrib.pop(qn("w:hAnsiTheme"), None)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        if name != "Normal":
            style.font.color.rgb = INK
    return doc


def build(register, events, date=None, out=Path("briefs")):
    date = date or register.tanggal.max()
    register = register[register.tanggal <= date]
    today = register[register.tanggal == date].sort_values(["dampak", "waktu"], ascending=False)
    if today.empty:
        raise ValueError(f"Register has no rows for {date}")
    doc = new_document(date)
    doc.add_heading("Brief risiko harian", 1)
    doc.add_paragraph(f"{DAYS[pd.Timestamp(date).weekday()]}, {long_date(date)}. {len(today)} catatan, "
                      f"{sum(today.verifikasi == 'Terbatas')} masih perlu dikonfirmasi.")
    for i, r in enumerate(today.head(3).itertuples(), 1):
        doc.add_heading(f"{i}. {r.lokasi}: {r.kategori.lower()}, dampak {r.dampak} dari 5", 2)
        add_link(add_text(doc, "", f"{r.fakta} "), "Sumber", r.url)
        add_text(doc, "Risiko", r.penilaian)
        add_text(doc, "Belum pasti", r.belum_verifikasi)
        add_text(doc, "Tindakan", r.tindak_lanjut)
    if len(today) > 3:
        doc.add_heading("Catatan lain", 2)
        for r in today.iloc[3:].itertuples():
            doc.add_paragraph(r.fakta)
    doc.add_heading("Gempa di sekitar lokasi", 2)
    doc.add_paragraph(quake_text(register, events, date))
    doc.sections[0].footer.paragraphs[0].text = (
        "Lokasi memakai ibu kota provinsi sebagai contoh. Sumber: ANTARA dan BMKG.")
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
