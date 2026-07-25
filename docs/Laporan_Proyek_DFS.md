# Laporan Proyek: Simulasi Mini Distributed File Storage (Mini-DFS)

## 1. Analisis Kebutuhan Sistem
Sistem *Mini Distributed File Storage* (Mini-DFS) ini dikembangkan untuk mensimulasikan cara kerja sistem penyimpanan data skala besar seperti Hadoop Distributed File System (HDFS). Sistem membutuhkan tiga komponen utama:
1. **Master Node**: Bertugas murni untuk mencatat *metadata* (lokasi file, ukuran, kepemilikan) tanpa menyimpan file aslinya, serta mendeteksi keberadaan *Storage Node* melalui mekanisme *heartbeat*.
2. **Storage Node**: Bertugas murni sebagai pekerja kasar yang menyimpan potongan *bytes* (chunk) fisik di dalam *harddisk* lokal dan melaporkan keberadaannya ke Master.
3. **Client**: Aplikasi antarmuka yang memecah file (*splitting*) menjadi potongan kecil (default 1MB) sebelum dikirim, dan menggabungkannya kembali (*merging*) saat diunduh.

## 2. Desain Arsitektur
Arsitektur menggunakan pola *Master-Worker* yang dibungkus di dalam jaringan terisolasi Docker.

**Diagram Arsitektur & Aliran Replikasi**
```mermaid
graph TD
    Client[Client App] -->|1. Minta Izin Upload| Master[(Master Node / Metadata)]
    Master -->|2. Beri Alokasi Node| Client
    Client -->|3a. Upload Chunk 1| Node1[Storage Node 1]
    Client -->|3b. Replikasi Chunk 1| Node2[Storage Node 2]
    Client -.->|Chunk berikutnya| Node3[Storage Node 3]
    
    Node1 -->|Heartbeat| Master
    Node2 -->|Heartbeat| Master
    Node3 -->|Heartbeat| Master
```
- **Arsitektur**: Klien berkomunikasi terpisah antara Master (hanya untuk metadata) dan Node (hanya untuk transfer data berat).
- **Metadata**: Disimpan terpusat di Master Node dalam bentuk JSON.
- **Alokasi File**: Klien akan diinstruksikan oleh Master untuk mengirim setiap *chunk* ke setidaknya 2 Node yang berbeda (Replication Factor = 2) secara acak (*random assignment*).

## 3. Perancangan Metadata
Metadata adalah identitas data. Master Node menyimpan metadata setiap file dalam skema JSON berikut:
```json
{
  "files": {
    "laporan.docx": {
      "id": "8a7b6c5d",
      "filename": "laporan.docx",
      "owner": "Kelompok_1",
      "size": 2048576,
      "node": ["node1", "node2", "node3"],
      "replica": 2,
      "permission": "rw-r--r--",
      "timestamp": "2026-07-25T18:32:00Z",
      "chunks": ["laporan.docx_8a7b6c5d_part0", "laporan.docx_8a7b6c5d_part1"]
    }
  }
}
```

## 4. Desain Alokasi File
File berukuran besar tidak di-upload utuh. 
1. Klien membaca file menggunakan fungsi `chunker.py`.
2. File dipecah menjadi bagian-bagian kecil berukuran maksimal 1 MB per bagian.
3. Setiap potongan diberi identitas unik, misalnya: `laporan.docx_8a7b6c5d_part0`.
4. Master menugaskan (secara acak) Node mana saja yang harus menyimpan `part0`, dan Node mana untuk `part1`. Hal ini meratakan beban penyimpanan (*Load Balancing*).

## 5. Simulasi Replikasi
Replikasi bertujuan mencegah kehilangan data jika ada server yang rusak.
**Skenario**: Klien meng-*upload* *chunk* ke-1 (`part0`) dengan faktor replikasi 2.
- Master memilih **Node 1** dan **Node 2** yang sedang aktif.
- **Alur**: Client Upload `part0` --> Node 1 (Sukses). Client kemudian melakukan *looping* replikasi --> Node 2 (Sukses sebagai Backup). Jika Node 2 gagal, Klien bisa melapor atau beralih ke Node 3.

## 6. Analisis Konsistensi
**Skenario Ketidakkonsistenan**:
Misalkan Node 1 mencatat nilai "stok = 50", sedangkan Node 2 mencatat "stok = 45" karena replikasinya terputus (*Partial Failure*). 
- **Strong Consistency**: Klien tidak diizinkan membaca file sama sekali sampai Node 1 dan Node 2 memiliki nilai yang sama (Sistem dikunci/lock sementara). Ini sangat aman tapi lambat.
- **Eventual Consistency**: Klien bebas membaca data dari Node mana saja (meskipun mungkin Klien A mendapat 50 dan Klien B mendapat 45). Namun, di latar belakang, Master perlahan-lahan menyinkronkannya kembali.
- **Pilihan Kita**: Proyek DFS kita condong pada **Eventual Consistency**. Pada skala *big data*, menunda Klien demi sinkronisasi akan mematikan performa (terlalu banyak *bottleneck*). Mengorbankan akurasi sepersekian detik demi performa kecepatan dinilai lebih berharga (*High Availability*).

## 7. Analisis Failure Handling
**Skenario**: Node 2 tiba-tiba mati terbakar (Disimulasikan dengan perintah `docker stop dfs_node2`).
1. Karena Master tidak menerima sinyal *heartbeat* dari Node 2 selama > 30 detik, Master menandai Node 2 sebagai **"Dead"**.
2. Saat Klien mengeksekusi perintah *download* dengan penamaan kustom (`python client_cli.py download testfile.txt recovered.txt`), Master menyadari bahwa sebagian data berada di Node 2 yang sudah mati, namun memiliki replikasi (Backup) di Node 3.
3. Klien yang dibekali logika *Failover* otomatis beralih untuk mengunduh data dari Node 3. Data terselamatkan (tergabung utuh menjadi `recovered.txt`) dan proses berjalan mulus tanpa terganggu oleh Node 2 yang mati.

## 8. Analisis Virtualisasi
Mengapa menggunakan **Docker**?
1. **Isolasi Penuh**: Setiap server Node berjalan di ruang hampa (*container*) sendiri yang memisahkannya dari Node lain secara fisik, meskipun dijalankan di satu laptop.
2. **Lingkungan Jaringan Simulasi (*Bridge Network*)**: Docker Compose menyediakan jaringan DNS lokal sehingga Node1 bisa memanggil Master hanya dengan URL `http://master:8000` layaknya server sungguhan.
3. **Reproduktibilitas**: Tidak perlu pusing mengatur instalasi Python dan *library*; cukup gunakan `docker-compose up` dan seluruh ekosistem (5 mesin) hidup seketika.

## 9. Analisis Keamanan
Sistem penyimpanan sangat rentan. Berikut identifikasi 5 ancaman dan usulan mekanismenya:
1. **Unauthorized Access (Akses Ilegal)** --> Mekanisme: **Authentication**. Di sistem ini, diterapkan Header `api-key` rahasia (contoh: `super_secret_dfs_key_2026`) untuk mencegah orang luar memanggil fungsi Master.
2. **Data Leakage (Kebocoran Data di Disk)** --> Mekanisme: **Permission & Encryption**. Akses metadata dibatasi hak akses `rw-r--r--`, dan idealnya data di-enkripsi (AES) saat tersimpan (*Data at Rest*).
3. **Malware / Data Corruption** --> Mekanisme: **Hashing Checksum**. Menggunakan modul `security.py` (SHA256) untuk mengecek apakah *bytes* yang diterima cacat/disusupi virus saat transmisi.
4. **Brute Force (Serangan Permintaan Beruntun)** --> Mekanisme: **Firewall / Rate Limiting**. Membatasi jumlah *request upload/download* Klien per detik agar server Master tidak *crash*.
5. **Ransomware / Penghapusan Paksa** --> Mekanisme: **Backup (Replikasi)**. Jika Node 1 terinfeksi Ransomware, Master bisa menghancurkan Node 1 dan membangunnya ulang dari *copy* data di Node 2 dan 3.

## 10. Evaluasi Sistem
- **Availability (Ketersediaan)**: Sangat **Tinggi**. Berkat faktor replikasi 2, sistem tetap hidup meskipun 1 dari 3 node hancur total.
- **Manajemen Memori (Thrashing & Paging)**: Pemantauan OS (menggunakan pustaka *psutil* via `monitor.py`) menunjukkan bahwa meskipun menjalankan 5 *container* sekaligus, Sistem Operasi tidak mengalami gejala **Thrashing** (aktivitas *Swap/Virtual Memory* stabil). Hal ini dikarenakan mekanisme pemecahan file (*Chunking* berukuran 1MB) berhasil mencegah terjadinya lonjakan pemakaian RAM secara instan.
- **Scalability (Skalabilitas)**: **Horizontal**. Jika *user* bertambah menjadi 1000, kita hanya perlu menambahkan blok `node4`, `node5`, hingga `node100` di dalam `docker-compose.yml` tanpa mengubah kodingan program sedikit pun.
- **Performance (Kinerja)**: **Bottleneck Terbesar** ada pada Klien dan Jaringan Master. Karena file mengalir dari Klien ke Master lalu ke banyak Node secara berurutan, kecepatan *upload* sepenuhnya bergantung pada *bandwith* Klien.
- **Security (Keamanan)**: **Kelemahan Sistem** saat ini adalah penggunaan *API Key* statis yang dikirim dalam bentuk *plain text*. Sangat rentan terhadap penyadapan (Sniffing). Solusinya adalah migrasi ke JWT Token + protokol HTTPS.

## 11. Kesimpulan
- **Hasil Implementasi**: Sistem berhasil disimulasikan secara sempurna menggunakan Python FastAPI & Docker, mampu mendistribusikan potongan file secara menyebar, menyatukannya kembali, dan memantau status Node.
- **Kendala**: Menangani *timeout* ketika koneksi antar-container lambat, serta proses penggabungan kembali yang memakan RAM jika file terlalu besar.
- **Pembelajaran**: Kami memahami kedalaman konsep HDFS seperti pentingnya *Heartbeat*, memisahkan beban *Metadata* dan *Data Asli*, serta algoritma pembagian *Chunk*.
- **Rekomendasi Pengembangan**: Sistem perlu dilengkapi fitur *Auto Re-balancing* (memindahkan data secara mandiri dari node yang penuh ke node yang sepi) dan mode *overwrite/append* untuk mengedit file yang sudah ada.
