# Kamus data

Semua kolom wajib. Satu baris mewakili satu isu terpilih atau satu gempa.

| Kolom | Aturan |
|---|---|
| tanggal, waktu | YYYY-MM-DD WIB dan ISO 8601 berzona. Waktu publikasi ANTARA atau kejadian BMKG. |
| lokasi | Wilayah yang disebutkan. Gunakan negara jika daerah belum disebut. |
| kategori | Mobilitas (M), Keamanan termasuk kemanusiaan (S), Ekonomi termasuk energi (E), Tata kelola (G), Teknologi (T), Lainnya (L), atau Gempa untuk BMKG. Kode huruf hanya untuk audit berita. |
| dampak | 1 rutin, 2 kewaspadaan lokal atau sektoral, 3 potensi gangguan nyata atau lintas wilayah, 4 gangguan luas berat, 5 krisis. Ukur potensi operasional. Magnitudo tidak membuktikan kerusakan. |
| keandalan | Primer untuk pengukuran langsung BMKG, Sekunder untuk pemberitaan ANTARA. Indikator kedekatan sumber dengan fakta. |
| verifikasi | Terbatas bila baru ada pemberitaan, Terkonfirmasi bila fakta inti tersedia dari otoritas langsung. Status ini tidak mencakup akibat yang belum dibuktikan. |
| sumber, judul, url | ANTARA atau BMKG, judul dan tautan asal. Gunakan waktu untuk membedakan entri pada URL BMKG yang sama. |
| fakta | Ringkasan mandiri dengan atribusi. |
| penilaian | Interpretasi risiko oleh penilai. |
| belum_verifikasi | Informasi yang masih perlu dikonfirmasi. |
| tindak_lanjut | Pelaksana dan pemeriksaan yang disarankan. |

## Berkas data lain

| Berkas | Isi |
|---|---|
| bmkg_quakes.csv | Gempa M5+ dari feed BMKG yang bertambah setiap kolektor dijalankan. time_utc adalah waktu kejadian, collected_at adalah waktu pengambilan. |
| usgs_quakes.csv, usgs_quakes.json | Riwayat gempa M4,5+ dari USGS beserta kueri dan waktu pengambilan. Terpisah dari register. |
| collection_log.csv | Satu baris per sumber setiap kolektor dijalankan: waktu, jumlah entri, entri rusak, dan pesan kesalahan. Dibuat saat kolektor pertama kali dijalankan. |
| sites.csv | 38 ibu kota provinsi dari Wikidata sebagai pengganti lokasi perusahaan. |
| headlines.csv, ratings_a.csv, ratings_b.csv | 50 judul audit dan label dari dua penilai AI. |
