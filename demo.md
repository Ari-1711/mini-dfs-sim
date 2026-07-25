# Panduan dan Skrip Video Demonstrasi Tugas Besar 2 (Mini-DFS)

File ini berisi **panduan langkah demi langkah beserta kode (*command*)** yang wajib Anda ketikkan di terminal selama proses perekaman video demonstrasi. Silakan ikuti alur ini agar presentasi terstruktur dan durasinya pas (8-10 menit).

---

## 1. Pembukaan & Pengenalan (Durasi: ~1–1.5 Menit)

**Aksi:** 
- Tampilkan wajah Anda / presentasi *slide* awal jika ada.
- Tidak ada kode yang perlu dijalankan.

**Skrip Verbal:**
- "Halo, kami dari kelompok [Nama Kelompok]. Nama saya [Nama Anda] dan rekan saya [Nama Anggota Lain]. Hari ini kami akan mendemonstrasikan hasil Tugas Besar 2 Sistem Operasi kami yang berjudul *Mini Distributed File Storage Simulation*."
- "Studi kasus kami adalah merancang sistem penyimpanan file terdistribusi internal untuk sebuah startup, di mana file akan disebar ke berbagai server untuk keamanan dan efisiensi."
- "Kami membangun sistem ini menggunakan **Python** untuk logika API dan komunikasi antar node, serta **Docker & Docker Compose** untuk virtualisasi kelima *node* di dalam satu jaringan tertutup."

---

## 2. Penjelasan Arsitektur & Metadata (Durasi: ~1.5–2 Menit)

**Aksi & Kode:**
1. Tampilkan gambar **Diagram Arsitektur** (di layar atau dari file `docs/Laporan_Proyek_DFS.md`).
2. Buka terminal komputer Anda (Bukan di dalam Docker), lalu ketikkan perintah pembuktian virtualisasi:
   ```bash
   docker ps
   ```
   *(Tunjuk ke layar bahwa ada 1 container master, 3 node, dan 1 client yang sedang 'Up' di port masing-masing).*

3. Buka file `docs/metadata_schema.json` di layar atau jalankan perintah cek daftar file di klien untuk membuktikan struktur metadata:
   ```bash
   docker exec -it dfs_client python client/client_cli.py list
   ```

**Skrip Verbal:**
- "Seperti yang terlihat di diagram, arsitektur kami terdiri dari 1 Master Node yang memegang catatan metadata, 3 Storage Node sebagai pekerja fisik penyimpanan, dan 1 Klien sebagai jembatan."
- *(Sambil menunjukkan `docker ps`)* "Sistem kami divirtualisasikan di dalam Docker. Ada 5 *container* yang sepenuhnya terisolasi dan berkomunikasi melalui `dfs_network`."
- *(Sambil menunjukkan Metadata JSON)* "Master Node tidak menyimpan data asli, melainkan mencatat JSON metadata ini. Bisa dilihat ada atribut lengkap seperti `id`, `filename`, `owner`, lokasi `node`, `replica`, hingga `timestamp`."

---

## 3. Demo Utama: Upload & Chunking File (Durasi: ~2 Menit)

**Aksi & Kode:**
1. Masuk ke dalam *container* klien:
   ```bash
   docker exec -it dfs_client /bin/bash
   ```
2. Buat sebuah file *dummy* berukuran ~2 MB bernama `demofile.txt`:
   ```bash
   dd if=/dev/urandom of=demofile.txt bs=1M count=2
   echo "BARIS TERAKHIR UNTUK BUKTI DEMO" >> demofile.txt
   ```
3. Lakukan proses *Upload*:
   ```bash
   python client/client_cli.py upload demofile.txt
   ```
   *(Tunggu sampai selesai dan tunjukkan log 'Successfully uploaded' di layar).*

**Skrip Verbal:**
- "Sekarang kita akan mendemokan fitur *upload*. Saya masuk ke dalam mesin Klien dan membuat sebuah file uji coba sebesar 2 MB bernama `demofile.txt`."
- "Saat saya jalankan perintah `upload`, Klien kita akan otomatis melakukan *Chunking*. File 2 MB tersebut diiris menjadi beberapa *block* berukuran masing-masing 1 MB. Lihat log di terminal, *chunk 0* dikirim ke Node X, dan *chunk 1* dikirim ke Node Y."

---

## 4. Demo Replikasi & Konsistensi (Durasi: ~1.5 Menit)

**Aksi & Kode:**
1. Buka terminal baru (atau gunakan *File Explorer* Windows) dan arahkan ke direktori proyek Anda.
2. Tunjukkan isi folder penyimpanan masing-masing Node menggunakan terminal host:
   ```bash
   dir storage_data\node_1
   dir storage_data\node_2
   dir storage_data\node_3
   ```
   *(Tunjukkan bahwa nama `demofile.txt_..._part0` muncul di **dua** folder node yang berbeda).*

**Skrip Verbal:**
- "Jika kita mengintip ke dalam folder fisik `storage_data`, terlihat bahwa satu *block* (misalnya `part0`) tidak hanya disimpan di Node 1, melainkan juga ada duplikatnya di Node 3. Ini membuktikan bahwa sistem **Replikasi** kami berjalan dengan Faktor Replikasi = 2."
- "Untuk konsep konsistensinya, kami memilih **Eventual Consistency**. Alasannya, di dalam sistem file berukuran besar, *Strong Consistency* akan membuat sistem lambat karena Klien harus menunggu seluruh node tersinkronisasi 100%. Dengan *Eventual Consistency*, Klien bisa beraktivitas cepat, asalkan 'pada akhirnya' node cadangan akan sama dengan aslinya."

---

## 5. Demo Simulasi Failure Handling / Node Mati (Durasi: ~2 Menit)

**Aksi & Kode:**
1. Dari terminal host (Windows), matikan Node 2 secara paksa:
   ```bash
   docker stop dfs_node2
   ```
2. Ketikkan perintah ini untuk membuktikan Node 2 mati:
   ```bash
   docker ps -a | findstr dfs_node2
   ```
3. Kembali ke terminal Klien (di dalam container Docker Klien), jalankan proses **Download** ke nama file baru:
   ```bash
   python client/client_cli.py download demofile.txt file_selamat.txt
   ```
4. Buktikan file tidak rusak dengan membaca baris akhirnya:
   ```bash
   tail -n 5 file_selamat.txt
   ```

**Skrip Verbal:**
- "Sekarang kita akan menguji *Fault Tolerance*. Bayangkan terjadi bencana dan Node 2 terbakar mati. Saya sudah men-*stop* Node 2."
- "Selanjutnya, Klien akan mencoba men-*download* file tadi. Normalnya, ini akan gagal karena sebagian data ada di Node 2. Namun..." *(jalankan perintah download)* "...Klien berhasil menyelamatkan datanya!"
- "Mengapa? Karena Master pintar. Ia mendeteksi ketiadaan *Heartbeat* dari Node 2, lalu Klien dialihkan secara otomatis ke Node 1 atau 3 yang bertindak sebagai cadangan replikasi. Terbukti file berhasil disatukan kembali saat kita cek baris terakhirnya."

---

## 6. Analisis Memori, Keamanan, & Penutup (Durasi: ~1 Menit)

**Aksi & Kode:**
1. Di terminal host (Windows), jalankan skrip pemantauan memori (RAM & Swap) Sistem Operasi:
   ```bash
   python utils/monitor.py
   ```

**Skrip Verbal:**
- "Terakhir, mari kita lihat performa memori pada level Sistem Operasi (Host) menggunakan skrip `monitor.py` buatan kami. Skrip ini secara langsung memantau kapasitas RAM dan Virtual Memory (Swap)."
- "Meskipun ada 5 mesin virtual berjalan secara bersamaan, dapat dilihat bahwa Sistem Operasi tidak mengalami gejala *Thrashing* (aktivitas Swap sangat stabil). Hal ini karena mekanisme *chunking* (pemotongan file) berukuran kecil pada DFS ini berhasil mencegah lonjakan memori fisik (RAM) secara drastis saat proses transmisi data."
- "Dari segi keamanan, prototipe ini sudah dilengkapi verifikasi integritas data (checksum SHA-256) untuk anti-tampering dan isolasi jaringan tertutup Docker. Sistem ini juga sangat *Scalable*, kita tinggal menambahkan baris baru di `docker-compose` jika ingin memasukkan Node 4, 5, dan seterusnya."
- "Sekian dari kelompok kami, prototipe Mini-DFS terbukti tangguh, *fault-tolerant*, dan siap mendukung penyimpanan terdistribusi berkecepatan tinggi. Terima kasih."
