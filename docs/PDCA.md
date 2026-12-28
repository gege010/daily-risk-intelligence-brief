# PDCA · 22 Desember 2026

**Plan** — Uji apakah dua penilai menerapkan kategori dan skala dampak secara konsisten pada semua 50 judul ANTARA, termasuk yang tidak masuk register.

**Do** — Penilai AI pertama menyimpan first.csv. Agen AI kedua dengan konteks terpisah hanya menerima sample.csv dalam urutan acak dan pedoman label. Hasil independen ada di second.csv. Keduanya menggunakan judul. Ini uji antarpenilai AI, bukan pengukuran akurasi atau uji ulang oleh manusia yang sama.

**Check** — Gabungkan berdasarkan id. Kategori sama pada 42/50 (84%), dampak sama pada 38/50 (76%). Rata-rata selisih absolut skor 0,24 poin. Semua 12 perbedaan skor berjarak satu tingkat. Persentase ini tidak dikoreksi terhadap peluang kecocokan acak.

**Tambahan 28 Desember 2026** — Setelah dikoreksi terhadap kecocokan acak, kappa Cohen untuk kategori adalah 0,80 (interval 95% 0,66–0,92). Kappa berbobot linear untuk dampak adalah 0,60 (0,38–0,79). Rinciannya ada di reports/agreement.csv.

**Act** — Pada putaran berikutnya, tambahkan contoh pembeda skor 1 dan 2 untuk kegiatan pencegahan rutin. Minta peninjauan manusia untuk kasus ambigu sebelum eskalasi. Pertahankan kedua label asli untuk audit dan ukur kembali pada 50 judul baru.
