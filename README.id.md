# Daily Risk Intelligence Brief

Versi lengkap: [README bahasa Inggris](README.md).

Proyek ini membantu manajer operasional yang memiliki lokasi di berbagai daerah Indonesia. Brief satu halaman menjawab apa yang terjadi hari ini. Riwayat gempa sepuluh tahun, yang diolah dengan SQL, menunjukkan lokasi mana yang perlu disiapkan lebih dulu.

![Brief satu halaman untuk 22 Desember 2026](reports/figures/brief_2026-12-22.png)

Bagian terakhir brief membandingkan gempa BMKG terbaru dengan daftar lokasi. Pada edisi ini, satu dari tiga gempa sepekan cukup dekat dan dangkal untuk ditanyakan ke tim lokasi: M5,1 pada jarak 134 km dari Bandar Lampung.

![Peta gempa dangkal M5+ dan sepuluh ibu kota provinsi yang paling terpapar](reports/figures/exposure_map.png)

- **Prioritas kesiapan gempa:** mulai dari Bengkulu (49 hari aktif) dan Jayapura (34), karena hanya keduanya yang masuk lima besar pada radius 100, 150, dan 200 km. Sofifi (54) dan Wamena (33) menyusul, karena sebagian besar gempanya berjarak lebih dari 100 km. Hari aktif berarti ada gempa M5+ dengan kedalaman maksimal 70 km dalam radius 150 km.
- **Kondisi terbaru:** 29 gempa M5+ dalam 30 hari sampai 27 Desember 2026. Mediannya 16, jadi di atas biasanya tetapi belum ekstrem.
- **Berita 22 Desember 2026:** dari 50 judul, 9 lolos filter dan 3 dipilih. Kata kuncinya memuat kata dari judul hari itu, jadi angka ini bukan uji mutu filter. Ketiganya masih perlu dikonfirmasi.
- **Konsistensi dua penilai AI:** kappa kategori 0,80 dan kappa berbobot dampak 0,60. Angka ini mengukur kesepakatan, bukan kebenaran, dan belum ada penilai manusia.

Riwayat gempa berasal dari USGS dan disimpan terpisah dari register. Sumber data gempa pada register: BMKG. Judul berita milik ANTARA. Riwayat berita baru tersedia untuk satu edisi, jadi belum ada tren berita.

Dokumen kerja: [SOP](docs/SOP.md), [kamus data](docs/codebook.md), [PDCA](docs/PDCA.md). Cara menjalankan ada di [README utama](README.md#reproduce).
