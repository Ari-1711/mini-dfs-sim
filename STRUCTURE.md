# Struktur Folder dan File (Mini-DFS-Sim)

Dokumen ini menjelaskan secara rinci arsitektur direktori proyek simulasi Mini Distributed File Storage (Mini-DFS) beserta fungsi spesifik dari masing-masing folder dan file yang ada di dalamnya.

```text
mini-dfs-sim/
│
├── docker-compose.yml          # File orkestrasi Docker yg mendefinisikn 1 Master, 3 Node, dan 1 Client.
├── config.py                   # File konfigurasi global (ukuran chunk, replikasi, kredensial, URL).
├── requirements.txt            # Daftar pustaka Python yg dibutuhkan (FastAPI, requests, psutil, dll).
├── README.md                   # Panduan utama cara menjalankan dan menguji proyek.
├── STRUCTURE.md                # Penjelasan rinci terkait struktur direktori.
│
├── master/                     # Direktori untuk Master Node (Metadata Server).
│   ├── Dockerfile              # Konfigurasi container untuk menjalankan server master.
│   ├── metadata_manager.py     # Modul inti utk mengelola, melacak, dan menyimpan metadata state (ID File, Owner, lokasi chunk) ke dlm format JSON.
│   └── master_server.py        # API Server FastAPI yg melayani pendaftaran Node, laporan heartbeat, serta permintaan lokasi upload/download.
│
├── storage_node/               # Direktori untuk Storage Node (Data Server).
│   ├── Dockerfile              # Konfigurasi container untuk menjalankan server penyimpanan.
│   └── node_server.py          # API Server FastAPI yg menerima potongan file fisik (chunk) dari klien, memverifikasinya, dan menyimpannya ke disk lokal.
│
├── client/                     # Direktori untuk Klien (Pengguna/Penguji).
│   ├── Dockerfile              # Konfigurasi container klien untuk simulasi interaksi pengguna.
│   ├── chunker.py              # Logika pemecah (splitter) file besar menjadi potongan kecil (chunk) dan penggabungnya kembali (merger) saat diunduh.
│   └── client_cli.py           # Antarmuka Command Line (CLI) utama bagi pengguna untuk mengeksekusi operasi `upload`, `download`, dan `list`. Mengandung logika kalkulasi metadata otomatis.
│
├── utils/                      # Direktori untuk modul-modul pendukung analisis & utilitas umum.
│   ├── monitor.py              # Skrip pemantauan sumber daya yang menggunakan library `psutil` untuk mengecek penggunaan RAM & Swap.
│   └── security.py             # Kumpulan fungsi keamanan, termasuk hashing SHA-256 untuk memverifikasi integritas checksum data.
│
├── storage_data/               # Direktori volume host (tempat fisik penyimpanan data).
│   ├── node_1/                 # Penyimpanan nyata(diharddisk) untuk data milik Container Node 1.
│   ├── node_2/                 # Penyimpanan nyata untuk data milik Container Node 2.
│   └── node_3/                 # Penyimpanan nyata untuk data milik Container Node 3.
│
└── docs/                       # Direktori untuk dokumentasi, skema, dan laporan analisis. (optional)
    ├── architecture_diagram.png # Gambar visualisasi arsitektur sistem DFS.
    ├── metadata_schema.json    # Contoh skema struktur metadata file (File ID, Nama, Owner, dll) dalam bentuk JSON.
    └── consistency_analysis.md # Laporan analitis mengenai skenario ketidakkonsistenan data (Strong vs Eventual Consistency).
```

## Penjelasan Komponen Utama

### 1. Root Layer (Lapisan Dasar)
Lapisan ini berisi pengatur konfigurasi global (`config.py`) yang menjadi parameter acuan bagi seluruh komponen. Penggunaan `docker-compose.yml` di sini berfungsi sebagai "jembatan" yang menghubungkan kelima komponen terpisah (Master, Node1, Node2, Node3, Client) ke dalam satu jaringan yang sama agar bisa saling berkomunikasi.

### 2. Master Layer (Lapisan Pengatur)
File di dalam folder `master/` berperan sebagai **otak** sistem. File fisik Anda tidak disimpan di sini; melainkan hanya **"Buku Catatan"** (metadata). File `master_server.py` terus mendengarkan laporan dari node (`heartbeat`) agar ia tahu node mana saja yang sedang aktif sebelum membagikan tugas penyimpanannya.

### 3. Storage Layer (Lapisan Penyimpanan Pekerja)
File di dalam `storage_node/` bertugas murni sebagai "pekerja kasar". File `node_server.py` hanya menerima potongan data mentah dan langsung menyimpannya ke dalam direktori host (`storage_data/`). Ia tidak tahu-menahu apakah potongan data itu adalah bagian dari PDF atau DOCX.

### 4. Client Layer (Lapisan Pengguna)
Ini adalah "pintu gerbang" bagi Anda. Ketika Anda menggunakan `client_cli.py` untuk meng-*upload* file, secara diam-diam skrip ini menggunakan `chunker.py` untuk membelah file Anda layaknya kue, lalu mengirimkannya sepotong demi sepotong ke berbagai Node (berdasarkan petunjuk dari Master).
