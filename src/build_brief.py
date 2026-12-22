from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from validate import validate, DB, pd, Path


def build(d):
    date = d.tanggal.max()
    today = d[d.tanggal==date].sort_values(["dampak","waktu"],ascending=False)
    age = (pd.Timestamp(date)-pd.to_datetime(d[d.sumber=="BMKG"].tanggal)).dt.days
    doc = Document()
    s = doc.sections[0]
    s.page_width,s.page_height = Cm(21),Cm(29.7)
    s.left_margin=s.right_margin=Cm(2)
    s.top_margin=s.bottom_margin=Cm(1.9)
    navy,teal = "173451","086C67"

    def line(title,body="",size=12,before=0,color=teal):
        p = doc.add_paragraph()
        f = p.paragraph_format
        f.space_before,f.space_after,f.line_spacing = Pt(before),Pt(7),1.16
        for text,bold,c in [(title,True,color),(body,False,navy)]:
            r = p.add_run(text)
            r.bold = bold
            r.font.name = "Calibri"
            r.font.size = Pt(size)
            r.font.color.rgb = RGBColor.from_string(c)
        return p

    line("INTELIJEN RISIKO     /     "+date+"     •     WIB",size=10)
    line("Prioritas operasional hari ini",size=23,color=navy)
    line(f"{len(today)} catatan hari ini   /   {sum(today.verifikasi=='Terbatas')} perlu konfirmasi   /   {sum(today.dampak>=3)} berskor 3–5")
    for i,r in enumerate(today.head(3).itertuples(),1):
        p=line(f"0{i}    {r.lokasi}   ·   {r.kategori}   /   {r.dampak} dari 5     ",size=14,before=10,color=navy)
        link=OxmlElement("w:hyperlink")
        link.set(qn("r:id"),p.part.relate_to(r.url,RT.HYPERLINK,is_external=True))
        run=p.add_run(r.sumber+" ↗")
        run.font.size=Pt(10)
        run.underline=True
        run.font.color.rgb=RGBColor.from_string(teal)
        link.append(run._r)
        p._p.append(link)
        line("Fakta   ",r.fakta)
        line("Penilaian   ",r.penilaian)
        line("Belum terverifikasi   ",r.belum_verifikasi)
        line("Rekomendasi   ",r.tindak_lanjut)
    line("Tren gempa dalam register",size=14,before=11,color=navy)
    line(f"{sum(age<7)} catatan dalam 7 hari terakhir, dibanding {sum(age.between(7,13))} pada 7 hari sebelumnya. ",
         "Hitungan mengikuti cakupan feed BMKG. Sampel berita belum cukup untuk menilai tren pemberitaan.")
    s.footer.paragraphs[0].text = "ANALISIS HARIAN     /     Sumber dapat dibuka melalui tautan pada setiap isu."
    doc.save(Path("briefs")/f"{date}.docx")


if __name__=="__main__":
    build(validate(pd.read_csv(DB)))

