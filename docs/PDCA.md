# PDCA · 22 Desember 2026

**Plan** — Uji apakah dua penilai menerapkan kategori dan skala dampak secara konsisten pada semua 50 judul ANTARA, termasuk yang tidak masuk register.

**Do** — Penilai AI pertama menyimpan ratings_a.csv. Agen AI kedua dengan konteks terpisah hanya menerima headlines.csv dalam urutan acak dan pedoman label. Hasil independen ada di ratings_b.csv. Keduanya menggunakan judul. Ini uji antarpenilai AI, bukan pengukuran akurasi atau uji ulang oleh manusia yang sama.

**Check** — Gabungkan berdasarkan id. Kategori sama pada 42/50 (84%), dampak sama pada 38/50 (76%). Rata-rata selisih absolut skor 0,24 poin. Semua 12 perbedaan skor berjarak satu tingkat. Persentase ini tidak dikoreksi terhadap peluang kecocokan acak.

**Tambahan 28 Desember 2026** — Setelah dikoreksi terhadap kecocokan acak, kappa Cohen untuk kategori adalah 0,80 (interval 95% 0,66–0,92). Kappa berbobot linear untuk dampak adalah 0,60 (0,38–0,79). Rinciannya ada di reports/agreement.csv.

**Act** — Pada putaran berikutnya, tambahkan contoh pembeda skor 1 dan 2 untuk kegiatan pencegahan rutin. Minta peninjauan manusia untuk kasus ambigu sebelum eskalasi. Pertahankan kedua label asli untuk audit dan ukur kembali pada 50 judul baru.

# PDCA · 28 Desember 2026

**Plan**: periksa ulang apakah README dan brief didukung oleh kode dan data.

**Do**: hitung ulang angka tahunan dengan cara terpisah, uji peringkat pada tiga radius, dan cocokkan isi brief dengan pertanyaan manajer.

**Check**: periode 12 bulan terakhir ternyata memuat 366 hari, sehingga tertulis 391 gempa padahal 389, dan tahun sebelumnya 177 padahal 179. Peringkat Sofifi dan Wamena bergantung pada radius. Brief memuat tiga dari empat catatan hari itu tanpa menyebut yang keempat, dan belum membandingkan gempa dengan lokasi. Kolektor tidak menyimpan apa pun bila satu sumber gagal.

**Act**: perbaiki kueri, tampilkan peringkat pada tiga radius, tambahkan bagian Gempa di sekitar lokasi serta catatan lain pada brief, dan pisahkan pengumpulan tiap sumber. Edisi 22 Desember dibangun ulang dari register yang sama.
