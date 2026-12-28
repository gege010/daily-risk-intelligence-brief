# Daily Risk Intelligence Brief

Brief pagi satu halaman untuk manajer operasional yang punya lokasi di berbagai daerah Indonesia. Isinya berita yang bisa mengganggu lokasi, gempa terbaru di dekatnya, dan hal yang masih perlu dikonfirmasi. Riwayat gempa sepuluh tahun, yang diolah dengan SQL, menunjukkan lokasi mana yang perlu bersiap lebih dulu.

[English](README.md) · [Hasil dan metode](docs/analysis.md) (Inggris) · [Contoh brief di Word](briefs/2026-12-22.docx) · [Dashboard Excel](dashboard/risk_dashboard.xlsx)

## Lokasi mana yang perlu bersiap lebih dulu?

![Peta gempa dangkal M5+ dan lima ibu kota provinsi yang paling terpapar pada radius 100, 150, dan 200 km](reports/figures/exposure_map.png)

**Bengkulu dan Jayapura.** Saya menghitung hari dengan gempa dangkal M5+ di dekat 38 ibu kota provinsi. Hanya dua kota ini yang masuk lima besar pada radius 100, 150, maupun 200 km. Sofifi terbanyak pada 150 km, tetapi turun ke peringkat 8 pada 100 km. Tiga belas ibu kota tidak mengalaminya sama sekali dalam 150 km.

## Apa yang diterima manajer?

<img src="reports/figures/brief_2026-12-22.png" alt="Brief risiko 22 Desember 2026" width="520">

Ini edisi 22 Desember 2026, yang dibangun ulang pada 28 Desember untuk menambah bagian gempa. Satu dari tiga gempa BMKG pekan itu dekat dengan lokasi: M5,1, 134 km dari Bandar Lampung.

## Batasan

- Baru ada satu edisi, jadi belum ada tren berita.
- Filter berita memakai kata dari judul hari itu dan belum diuji pada hari lain.
- Ibu kota provinsi menggantikan lokasi perusahaan.
- Peringkat menghitung gempa yang sudah terjadi. Ini bukan ramalan, dan belum memperhitungkan tanah, bangunan, atau tsunami.
- Skor dampak ditentukan manusia. Dua penilai AI hanya memberi skor yang sama pada 38 dari 50 judul.

Cara menjalankan ada di [README utama](README.md#run-it). Dokumen kerja: [SOP](docs/SOP.md), [kamus data](docs/codebook.md), dan [catatan perbaikan](docs/PDCA.md).
