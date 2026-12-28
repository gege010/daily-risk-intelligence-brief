# PDCA

## 22 Desember 2026: apakah dua penilai AI sepakat?

**Plan.** Uji apakah dua penilai memakai kategori dan skala dampak secara konsisten pada 50 judul ANTARA, termasuk yang tidak masuk register.

**Do.** Penilai pertama mengisi ratings_a.csv. Penilai kedua bekerja dalam konteks terpisah, hanya menerima headlines.csv dalam urutan acak dan pedoman label, lalu mengisi ratings_b.csv.

**Check.** Kategori sama pada 42 dari 50 judul dan dampak sama pada 38 dari 50. Semua 12 perbedaan skor berjarak satu tingkat. Setelah dikoreksi terhadap kebetulan, kappa kategori 0,80 dan kappa berbobot dampak 0,60 (dihitung 28 Desember). Angka ini mengukur kesepakatan, bukan kebenaran.

**Act.** Tambahkan contoh pembeda skor 1 dan 2 untuk kegiatan pencegahan rutin. Minta manusia meninjau kasus yang ambigu. Simpan kedua label asli dan ukur lagi pada 50 judul baru.

## 28 Desember 2026: apakah README dan brief sesuai dengan data?

**Plan.** Cocokkan setiap angka dan klaim dengan kode dan data.

**Do.** Hitung ulang angka tahunan dengan cara lain, bandingkan peringkat pada tiga radius, dan baca brief sebagai manajer.

**Check.**
- Periode 12 bulan terakhir berisi 366 hari. Tertulis 391 gempa, seharusnya 389. Tahun sebelumnya tertulis 177, seharusnya 179.
- Peringkat Sofifi dan Wamena bergantung pada radius.
- Brief hanya memuat tiga dari empat catatan dan belum membandingkan gempa dengan lokasi.
- Bila satu sumber gagal, kolektor tidak menyimpan apa pun.

**Act.** Kueri tahunan diperbaiki, peringkat ditampilkan pada tiga radius, brief diberi bagian gempa di sekitar lokasi, dan setiap sumber dikumpulkan terpisah. Edisi 22 Desember dibangun ulang dari register yang sama.
