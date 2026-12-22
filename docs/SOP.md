# SOP harian

1. Jalankan collect setiap pergantian sif. Periksa tanggal dan jumlah entri di data/inbox-*.csv. Jika akses gagal, ulangi dan catat kekosongan cakupan. Jangan artikan kegagalan sebagai nihil insiden. Kolektor membandingkan URL berita dan waktu gempa dengan register.
2. Impor CSV sebagai UTF-8 dengan waktu sebagai teks. Cocokkan lokasi, kejadian, dan waktu lintas judul serta inbox lama. Gabungkan pembaruan kejadian yang sama. Periksa juga judul lain pada RSS untuk mengurangi kasus yang terlewat filter.
3. Pilih isu dengan paparan operasional yang jelas. Baca sumber, tulis fakta dengan bahasa sendiri, beri kategori dan skor, catat ketidakpastian serta tindakan beserta penanggung jawab. Jangan tempel isi berita. Tambahkan baris lengkap ke data/incidents.csv sesuai urutan header. Simpan sebagai CSV UTF-8 berkoma.
4. Jalankan validate. Perbaiki setiap kesalahan sebelum membangun laporan. Periksa tanggal terbaru terhadap tanggal sif. Bila tidak ada data baru, jangan edarkan brief lama sebagai edisi baru.
5. Bangun dashboard dari CSV. Power Query membaca tabel Insiden di Register, lalu PivotTable merangkum hasil Kueri. Perubahan CSV memerlukan regenerasi workbook. Cek total pivot terhadap baris CSV dan angka verifikasi terbatas terhadap sumber.
6. Bangun brief. Periksa tautan serta tampilan satu halaman di Word. Ringkas teks sumber di register dan bangun ulang jika meluber. Jika kurang dari tiga isu tersedia, laporkan kekurangan tanpa menambah isu fiktif.
7. Catat koreksi dan tindak lanjut di PDCA. Untuk audit berikutnya, bekukan 50 berita dengan id 0–49, simpan label awal, acak sampel, dan minta penilai kedua mengisi label tanpa akses ke hasil awal. Jalankan agreement dan bahas perbedaan.
