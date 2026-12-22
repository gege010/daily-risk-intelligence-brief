# Daily Risk Intelligence Brief

A daily workflow that turns public news and hazard feeds into a structured incident database, an Excel dashboard, and a one-page management brief.

[Register](data/incidents.csv) · [Dashboard Excel](dashboard/risk_dashboard.xlsx) · [Brief 22 Desember 2026](briefs/2026-12-22.docx) · [SOP](docs/SOP.md) · [Kamus data](docs/codebook.md) · [PDCA](docs/PDCA.md)

## Edisi 22 Desember 2026

Dari 50 judul [ANTARA](https://www.antaranews.com/rss/terkini.xml), sembilan lolos filter awal. Tiga dipilih untuk pemantauan akses layanan, arus kendaraan, dan pengamanan pompa. Enam lainnya terkait kesiapan rutin, prakiraan, atau pemulihan jembatan tanpa informasi gangguan baru yang cukup spesifik. Register juga mencakup 15 gempa dari [BMKG](https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json), termasuk satu pada tanggal laporan. Feed bergulir dapat berubah. Judul gempa disusun dari parameter BMKG. Isi artikel tidak disimpan dalam repo.

Dashboard menghitung seluruh register. Brief mengambil maksimal tiga catatan pada tanggal terbaru, menurut dampak lalu waktu WIB terbaru. Skor adalah penilaian awal berbasis metadata. Jumlah berita tidak mengukur frekuensi kejadian di lapangan.

## Menjalankan di Windows

Gunakan Python 3.11, curl di PATH, dan Excel desktop dengan Power Query untuk regenerasi XLSX. Jalankan dari akar repo di PowerShell.

~~~powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/collect.py
# Tinjau inbox dan tambahkan baris terpilih ke register sesuai SOP.
.venv\Scripts\python src/validate.py
.venv\Scripts\python src/dashboard.py
.venv\Scripts\python src/build_brief.py
.venv\Scripts\python src/agreement.py
.venv\Scripts\python -m unittest discover -s tests -v
~~~

Tutup keluaran sebelum regenerasi. XLSX dan DOCX bertanggal sama akan ditimpa. Word hanya diperlukan untuk meninjau tampilan cetak. Proses dijalankan sesuai kebutuhan, dengan keputusan editorial manual setiap hari.
