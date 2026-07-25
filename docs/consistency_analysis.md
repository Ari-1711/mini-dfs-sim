# Analisis Konsistensi (Consistency Analysis)

## 1. Skenario Ketidakkonsistenan
Misalkan dalam sistem file terdistribusi (DFS) kita, ada sebuah file JSON (misal `inventory.json`) yang menyimpan informasi stok barang. Sistem ini menggunakan faktor replikasi 2 (Replication Factor = 2), yang berarti file tersebut disimpan sekaligus di `Node1` dan `Node2`.

Akibat masalah jaringan atau *delay* pada sinkronisasi data, terjadi perbedaan isi (*inconsistency*) pada file tersebut di kedua node:
*   **Node1**: `stok = 50`
*   **Node2**: `stok = 45`

Jika ada klien yang mencoba men-*download* atau membaca file `inventory.json` saat ini, sistem dihadapkan pada dilema: data mana yang harus dikembalikan ke klien? Cara sistem menangani situasi inilah yang disebut dengan **Model Konsistensi**.

### C. Skenario Nyata Ketidakkonsistenan di `mini-dfs-sim`
Di dalam simulasi kode `mini-dfs-sim` yang kita buat, skenario ketidakkonsistenan yang paling mirip (ekuivalen) dengan masalah "stok 50 vs 45" terjadi pada saat **kegagalan replikasi parsial (*Partial Upload Failure*)**.

**Kronologinya dalam sistem kita:**
1. Klien ingin meng-*upload* sebuah *chunk* (potongan file data) dengan ukuran 1MB.
2. Master Node memberi tahu Klien: *"Simpan chunk ini ke Node1 dan Node2"* (karena faktor replikasinya 2).
3. Klien mulai mengirim file ke **Node1**. Berhasil! Node1 kini memiliki data terbaru.
4. Tiba-tiba jaringan Klien terputus sesaat, atau **Node2** mengalami *restart*. Klien **gagal** mengirim data ke Node2.
5. **Akibatnya (Inkonsistensi)**: Master mencatat bahwa *chunk* ada di Node1 dan Node2. Namun secara fisik, Node1 memiliki data tersebut (sukses), sedangkan Node2 **kosong/tertinggal** (gagal). 

Sama persis dengan skenario stok gudang di atas, satu node berhasil di-*update*, sementara node lainnya tertinggal akibat kendala jaringan.

---

## 2. Diskusi Model Konsistensi

### A. Strong Consistency (Konsistensi Kuat)
Dalam model ini, sistem menjamin bahwa klien akan **selalu** melihat data yang paling mutakhir (terbaru), tidak peduli dari node mana mereka membaca.
*   **Cara kerja dalam skenario**: Ketika ada perubahan stok menjadi 45, sistem akan "mengunci" (lock) Node1 dan Node2. Perubahan harus berhasil ditulis di **kedua** node. Jika Node1 gagal atau *offline*, maka operasi *update* dibatalkan (atau klien tidak diizinkan membaca sampai kedua node berstatus sama).
*   **Kelebihan**: Data selalu akurat 100%. Tidak ada kejadian klien mendapatkan data basi.
*   **Kekurangan**: Latensi (*delay*) sangat tinggi karena harus menunggu semua node sinkron. Ketersediaan (*availability*) menurun jika ada node yang mati.

### B. Eventual Consistency (Konsistensi Tertunda/Pada Akhirnya)
Dalam model ini, sistem mengizinkan node memiliki data yang berbeda untuk sementara waktu (seperti pada skenario Node1=50 dan Node2=45). Sistem menjamin bahwa **pada akhirnya** (seiring berjalannya waktu), semua node akan sinkron dan memiliki nilai yang sama.
*   **Cara kerja dalam skenario**: Klien bisa saja membaca `stok = 50` dari Node1 (data lama) atau `stok = 45` dari Node2 (data baru). Sistem akan terus berjalan, dan di latar belakang, protokol *gossip* atau mekanisme sinkronisasi akan menyamakan Node1 agar perlahan-lahan ikut menjadi 45 tanpa mengganggu atau mengunci *request* dari klien.
*   **Kelebihan**: Performa sangat cepat dan ketersediaan tinggi (*High Availability*). Klien tidak perlu menunggu *lock*.
*   **Kekurangan**: Klien mungkin melihat data usang (*stale data*) untuk sesaat.

---

## 3. Mana yang Dipilih dan Mengapa?

Untuk proyek **Mini Distributed File Storage (DFS)** kita, model yang **dipilih** adalah:
**Eventual Consistency (Konsistensi Pada Akhirnya)**

### Mengapa?
1. **Karakteristik Sistem File Skala Besar (DFS/HDFS)**: Pada sistem file terdistribusi (seperti HDFS atau Amazon S3), ukuran file (*chunk*) sangat besar. Memaksa *Strong Consistency* (menunggu semua file sebesar 1MB-64MB selesai direplikasi secara sinkron ke semua node sebelum merespons klien) akan memakan waktu terlalu lama dan menyebabkan macet (*bottleneck*).
2. **Fokus pada Ketersediaan (High Availability) & Toleransi Kegagalan (Fault Tolerance)**: Tujuan utama DFS adalah memastikan data selalu bisa diakses dan sistem tidak mati (*down*) meskipun ada node yang lambat. Dengan *Eventual Consistency*, klien tetap bisa mengakses file meskipun satu *Storage Node* sedang mengalami jeda pembaruan.
3. **Penyelesaian Konflik (Resolusi)**: Dalam praktiknya, DFS menangani versi file menggunakan stempel waktu (*timestamp*) atau *checksum*. Jika klien secara kebetulan membaca data dari Node1 (stok=50) padahal ada versi lebih baru di Node2 (stok=45), arsitektur *Eventual Consistency* memungkinkan Master Server mendeteksi ketertinggalan *timestamp* dari Node1 pada *heartbeat* berikutnya, lalu Master akan menimpa (replikasi ulang) data Node1 dengan versi terbaru dari Node2.

> **Kesimpulan**: *Strong Consistency* cocok untuk transaksi Bank atau Sistem Tiket, namun **Eventual Consistency** adalah standar baku (*best practice*) yang paling rasional dan efisien untuk arsitektur *Distributed File System* (DFS).
