# SOP harian

1. **Kumpulkan.** Jalankan `collect.py` setiap pergantian sif, lalu periksa jumlah baris di data/inbox-*.csv. Jika satu sumber gagal, ulangi beberapa saat kemudian. Kekosongan tercatat di data/collection_log.csv. Sumber yang gagal bukan berarti tidak ada kejadian.
2. **Saring.** Impor CSV sebagai UTF-8 dengan kolom waktu sebagai teks. Gabungkan judul tentang kejadian yang sama. Lihat juga judul lain di data/headlines_archive.csv, karena filter bisa melewatkan sesuatu.
3. **Tulis.** Pilih isu yang bisa mengganggu operasi. Baca sumbernya, lalu isi satu baris di data/incidents.csv: fakta dengan bahasa sendiri, kategori, skor dampak, hal yang belum pasti, serta tindakan dan penanggung jawabnya. Jangan menyalin isi berita.
4. **Validasi.** Jalankan `validate.py` dan perbaiki setiap kesalahan. Bila tidak ada data baru, jangan edarkan brief lama sebagai edisi baru.
5. **Olah.** Jalankan `analyze.py` dan `charts.py`. Bila tes menemukan angka README yang berbeda, perbarui README.
6. **Bangun brief.** Jalankan `build_brief.py`. Pastikan muat satu halaman di Word dan tautannya benar. Hubungi tim di lokasi yang disebut pada bagian gempa. Bila isu kurang dari tiga, biarkan kurang.
7. **Bangun dashboard.** Jalankan `dashboard.py` di Windows setiap kali register berubah, lalu cocokkan total PivotTable dengan jumlah baris CSV.
8. **Evaluasi.** Catat koreksi di [PDCA](PDCA.md). Untuk audit label berikutnya, ambil 50 judul baru dengan id 0 sampai 49 di headlines.csv. Dua penilai mengisi ratings_a.csv dan ratings_b.csv tanpa saling melihat.
