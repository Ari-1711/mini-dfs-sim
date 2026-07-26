# Skrip Presentasi Video Demo: Mini Distributed File Storage Simulation

---

## 1. Pembukaan & Latar Belakang Studi Kasus Startup

* **Topik:**
  * "Hari ini kami akan mendemokan Tugas Besar 2 Sistem Operasi: **Mini Distributed File Storage Simulation**."
* **Latar Belakang (Studi Kasus Startup):**
  * **Skenario:** Merancang sistem penyimpanan file internal untuk *startup*.
  * **Masalah:** Butuh penyimpanan yang aman, efisien, dan tangguh jika ada server yang rusak.
  * **Solusi:** File dipecah dan disebar ke berbagai *server* secara terdistribusi.

---

## 2. Penjelasan Arsitektur & Lingkungan Virtualisasi

> **TINDAKAN / VISUAL:**
> - Tampilkan **Diagram Arsitektur** sistem di layar.
> - Buka terminal komputer utama (Host) dan ketik pembuktian:
>   `docker ps`
> - Tunjuk ke 5 *container* (1 Master, 3 Node, 1 Client) yang berstatus *Up* / berjalan.

* **Komponen Arsitektur:**
  * **1 Master Node:** Otak sistem, hanya mengatur metadata.
  * **3 Storage Node:** Pekerja fisik yang menyimpan potongan-potongan file.
  * **1 Client:** Jembatan interaksi user dengan sistem.
* **Lingkungan Virtualisasi:**
  * Logika aplikasi dibangun menggunakan **Python**.
  * Sistem divirtualisasikan pakai **Docker & Docker Compose**.
  * Kelima *node* tersebut terisolasi dan komunikasi terpusat via **Docker Network** (`dfs_network`).
  * Dapat dilihat dari output docker network inspect, jaringan mini-dfs-sim_dfs_network menggunakan driver bridge privat dengan Subnet 172.18.0.0/16. Seluruh container—mulai dari Master, Client, hingga DataNode 1, 2, dan 3—terhubung dan mendapatkan IP internal terisolasi masing-masing dari 172.18.0.2 sampai 172.18.0.6

---

## 3. Perancangan Metadata JSON

> **TINDAKAN / VISUAL:**
> - Masuk ke terminal Master Node: 
>   `docker exec -it dfs_master sh`
> - Tampilkan isi metadata: 
>   `cat metadata.json`
> - Tunjuk (*highlight*) beberapa *field* kunci di layar.

* **Konsep Metadata:**
  * Master tidak pernah simpan file data asli, melainkan hanya JSON metadata ini agar ringan.
* **Penjelasan Field Kunci:**
  * `id` & `filename`: Identitas unik dan nama file yang diunggah.
  * `owner`: Pemilik hak akses file.
  * `node`: Daftar lokasi fisik *storage node* tempat potongan file disimpan.
  * `replica`: Lokasi *server backup* untuk potongan tersebut.
  * `timestamp`: Penanda waktu aktivitas file.

---

## 4. Demo Upload & Chunking File

> **TINDAKAN / VISUAL:**
> - Masuk ke terminal Client: 
>   `docker exec -it dfs_client /bin/bash`
> - Buat file *dummy* ukuran 2 MB: 
>   `dd if=/dev/urandom of=demofile.txt bs=1M count=2`
>   `echo "BARIS TERAKHIR UNTUK BUKTI DEMO" >> demofile.txt`
> - Jalankan perintah Upload: 
>   `python client/client_cli.py upload demofile.txt`
> - Tunjuk log terminal yang memperlihatkan pemecahan *block*.

* **Simulasi Upload:**
  * Saya membuat file *dummy* (acak) berukuran 2 MB (`demofile.txt`).
* **Proses Chunking (Pemecahan):**
  * Saat perintah `upload` jalan, file 2 MB otomatis di-*chunking* jadi *block-block* kecil ukuran 1 MB.
  * **Distribusi:** *Chunk 0* meluncur ke Node tertentu, *Chunk 1* ke Node lain.
  * Beban *storage* jadi tersebar merata, tidak menumpuk di satu mesin.

---

## 5. Demo Replikasi & Konsistensi

> **TINDAKAN / VISUAL:**
> - Buka terminal baru (Host) atau *File Explorer* Windows.
> - Cek isi folder fisik tempat penyimpanan Node: 
>   `dir storage_data\node_1` 
>   `dir storage_data\node_2`
>   `dir storage_data\node_3`
> - Tunjuk bahwa *chunk* yang sama (misal `part0`) muncul di **dua** folder Node berbeda.

* **Bukti Replikasi:**
  * Mari kita intip folder fisik `storage_data`.
  * Bisa dilihat satu potongan *file* (misal `part0`) tersimpan ganda (misal di Node 1 sekaligus Node 3).
  * Sistem kami pakai Faktor Replikasi = 2 (1 *copy* utama, 1 cadangan).
* **Konsistensi (Eventual Consistency):**
  * Kami merancang sistem dengan **Eventual Consistency**.
  * **Alasan:** Kalau pakai *Strong Consistency*, sistem lambat karena Client harus nunggu seluruh Node sinkron 100%. 
  * Dengan *Eventual*, Client bisa kerja lebih cepat, *backup* diselesaikan di latar belakang. "Pada akhirnya" semua *copy* pasti sama.

---

## 6. Demo Failure Handling (Node Mati)

> **TINDAKAN / VISUAL:**
> - Di terminal Host (Windows), matikan Node 2 secara paksa:
>   `docker stop dfs_node2`
> - Buktikan Node 2 mati: 
>   `docker ps -a | findstr dfs_node2`
> - Kembali ke terminal Client, coba *download*: 
>   `python client/client_cli.py download demofile.txt file_selamat.txt`
> - Tampilkan isi akhir file untuk cek keutuhan: 
>   `tail -n 5 file_selamat.txt`

* **Skenario Bencana:**
  * Uji coba *Fault Tolerance*. Bayangkan server Node 2 mati mendadak (sudah di-*stop*).
* **Proses Recovery:**
  * Normalnya, proses *download* akan *error* karena ada potongan data yang nyangkut di Node 2.
  * Kenyataannya: Klien tetap sukses men-*download*!
* **Alasannya:**
  * Master selalu mengecek *Heartbeat* Node. Pas Node 2 mati, Master tahu.
  * Master langsung mengarahkan Client untuk ambil data dari Node 1 atau 3 (tempat *backup*-nya).
  * Terbukti teks "BARIS TERAKHIR" di ujung file utuh dan tidak cacat.

---

## 7. Analisis Memori, Keamanan, & Skalabilitas

> **TINDAKAN / VISUAL:**
> - Di terminal Host (Windows), pantau OS dengan skrip utilitas:
>   `python utils/monitor.py`
> - Tunjuk metrik **RAM** dan aktivitas **Swap / Paging**.

* **Analisis Memori (RAM, Paging, Swap):**
  * Meskipun jalan 5 mesin virtual (Docker) berbarengan, OS tidak mengalami *Thrashing*.
  * Aktivitas Paging/Swap sangat stabil berkat metode *chunking*.
  * Pemotongan file kecil mencegah lonjakan ekstrem pada pemakaian RAM saat proses transmisi data.
* **Keamanan (Hashing):**
  * Tiap data dilengkapi algoritma SHA-256 *Checksum*.
  * Berfungsi sebagai pengaman integritas (*anti-tampering*) agar file tidak bisa dimodifikasi diam-diam.
* **Skalabilitas:**
  * Dirancang sangat fleksibel (*scalable*).
  * Jika startup butuh server tambahan, tinggal *"copy-paste"* blok Node baru di `docker-compose.yml`.

---

## 8. Penutup & Kesimpulan

> **TINDAKAN / VISUAL:**
> Tampilkan wajah lagi di kamera, senyum.

* **Kesimpulan:**
  * Prototipe Mini-DFS terbukti menjawab tantangan studi kasus startup:
    * **Cepat** berkat arsitektur terdistribusi dan *Eventual Consistency*.
    * **Aman & Tangguh** (*Fault Tolerant*) karena replikasi otomatis.
    * **Ringan** karena dioptimasi agar ramah memori fisik dan terisolasi lewat Docker.
* **Salam Penutup:**
  * "Sekian presentasi dari kelompok kami."
  * "Terima kasih atas perhatiannya!"
