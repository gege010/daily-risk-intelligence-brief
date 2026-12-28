"""Build the Excel dashboard. Needs Windows with desktop Excel:  python src/dashboard.py"""
from pathlib import Path

import pandas as pd
from win32com.client import DispatchEx

from validate import DB, validate


def build(d):
    app = DispatchEx("Excel.Application")
    app.Visible = app.DisplayAlerts = False
    try:
        book = app.Workbooks.Add(-4167)
        raw = book.Sheets(1)
        raw.Name = "Register"
        clean = book.Sheets.Add()
        clean.Name = "Kueri"
        home = book.Sheets.Add()
        home.Name = "Ringkasan"
        raw.Range(f"A1:N{len(d)+1}").Value = tuple(map(tuple,[list(d.columns)] + d.values.tolist()))
        table = raw.ListObjects.Add(SourceType=1,Source=raw.Range("A1").CurrentRegion,XlListObjectHasHeaders=1)
        table.Name = "Insiden"
        table.TableStyle = "TableStyleMedium2"
        book.Queries.Add("Risiko",'let t = Excel.CurrentWorkbook(){[Name="Insiden"]}[Content] in Table.SelectColumns(t,{"kategori","dampak","sumber","verifikasi"})')
        conn = 'OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=Risiko;Extended Properties=""'
        target = clean.ListObjects.Add(0,conn,None,1,clean.Range("A1"))
        qt = target.QueryTable
        qt.CommandType = 2
        qt.CommandText = "SELECT * FROM [Risiko]"
        qt.Refresh(False)
        if target.ListRows.Count != len(d):
            raise ValueError("Power Query")
        cache = book.PivotCaches().Create(1,target.Name)
        pivot = cache.CreatePivotTable(home.Range("B11"),"Profil")
        pivot.PivotFields("kategori").Orientation = 1
        pivot.PivotFields("dampak").Orientation = 2
        pivot.AddDataField(pivot.PivotFields("sumber"),"Jumlah", -4112)
        pivot.TableStyle2 = "PivotStyleMedium9"
        for sheet in (raw,clean):
            sheet.Activate()
            sheet.UsedRange.Columns.AutoFit()
            for col in sheet.UsedRange.Columns:
                col.ColumnWidth = min(49,col.ColumnWidth+3)
            sheet.UsedRange.WrapText = True
            sheet.UsedRange.Rows.AutoFit()
            app.ActiveWindow.SplitRow = 1
            app.ActiveWindow.FreezePanes = True
        home.Activate()
        app.ActiveWindow.DisplayGridlines = False
        home.Range("A1:K24").Interior.Color = 0xFAF7F2
        home.Range("B:J").ColumnWidth = 13
        home.Range("B:B").ColumnWidth = 22

        def band(address,value,size=11,color=0x48301A):
            area = home.Range(address)
            area.Merge()
            area.Interior.Color = color
            area.Font.Color = 0xffffff
            area.Font.Size = size
            area.Font.Bold = True
            area.VerticalAlignment = -4108
            area.IndentLevel = 1
            area.Cells(1,1).Formula = value

        band("B2:J3","Risiko operasional   /   Seluruh catatan",18)
        for i,(label,expr) in enumerate([("Catatan","COUNTA(Insiden[judul])"),("Dampak 3–5",'COUNTIF(Insiden[dampak],">=3")'),("Verifikasi terbatas",'COUNTIF(Insiden[verifikasi],"Terbatas")')]):
            x,y = "BEH"[i],"DGJ"[i]
            band(x+"5:"+y+"5",label,11,0x746410)
            band(x+"6:"+y+"7","="+expr,18,0x746410)
        band("B9:J9","Jumlah catatan menurut kategori dan skor dampak")
        band("B20:J20","Pembaruan   /   Edit Register, perbarui Kueri, lalu segarkan PivotTable.")
        home.Range("B22:J22").Merge()
        home.Range("B22").Value = "Sumber   ANTARA dan BMKG   •   Lihat Register untuk waktu WIB, tautan, analisis dan tindakan."
        home.Range("H11:J11").Merge()
        home.Range("H11").Value = "Distribusi skor dampak"
        home.Range("H11").Font.Bold = True
        for score in range(1,6):
            row = 11+score
            home.Range(f"H{row}").Value = score
            home.Range(f"I{row}").Formula = f"=COUNTIF(Insiden[dampak],H{row})"
            home.Range(f"J{row}:K{row}").Merge()
            home.Range(f"J{row}").Formula = f'=REPT("|",ROUND(20*I{row}/$B$6,0))'
            home.Range(f"J{row}").Font.Bold = True
            home.Range(f"J{row}").Font.Color = 0x746410 if score<3 else 0x2547BB
        home.Range("G12:H16").HorizontalAlignment = -4131

        app.CalculateFull()
        print(home.Range("B11:G16").Value,[home.Range(k).Value for k in ("B6","E6","H6")])
        book.SaveAs(str(Path("dashboard/risk_dashboard.xlsx").resolve()),51)
    finally:
        app.Quit()


if __name__ == "__main__":
    build(validate(pd.read_csv(DB)))
