# Mini Distributed File Storage (Mini-DFS) Simulation

Proyek ini adalah simulasi skala kecil dari sistem file terdistribusi (seperti HDFS) yang diimplementasikan menggunakan Python (FastAPI) dan diorkestrasi menggunakan Docker Compose.

## Arsitektur

![Architecture Diagram](https://raw.githubusercontent.com/Ari-1711/mini-dfs-sim/main/docs/architecture_diagram.png)

## Fitur Utama

- **Master Node (Metadata Server)**: Menyimpan informasi lokasi chunk, daftar file, dan mengelola pendaftaran Storage Node.
- **Storage Nodes (Data Server)**: Node pekerja yang menerima chunk (potongan file), menyimpannya di disk secara lokal, dan mengirimkan heartbeat ke Master.
- **Client CLI**: Memecah file menjadi chunk (default 1MB), berkomunikasi dengan Master untuk alokasi, mengunggah ke Node dengan replikasi, serta menggabungkan kembali file saat diunduh.
- **Replikasi**: Secara default data direplikasi ke 2 node (Replication Factor = 2).

## Prasyarat

- Docker
- Docker Compose

## Cara Menjalankan

1. **Jalankan Cluster**:
   Buka terminal di root direktori proyek ini, lalu jalankan:
   ```bash
   docker-compose up --build -d
   ```
   Ini akan menjalankan:
   - 1 Master Node (Port 8000)
   - 3 Storage Nodes (Port 8001, 8002, 8003)
   - 1 Client container (berjalan di background untuk akses CLI)

2. **Cek Status Container**:
   ```bash
   docker-compose ps
   ```

## Skenario Pengujian

Masuk ke dalam container client untuk menjalankan pengujian:

```bash
docker exec -it dfs_client /bin/bash
```

Di dalam container client, Anda dapat membuat file dummy dan mengujinya:

### 1. Upload File
```bash
# Buat file dummy sebesar ~2.5 MB
dd if=/dev/urandom of=testfile.bin bs=1M count=2
echo "Some text appended" >> testfile.bin

# Upload ke DFS
python client/client_cli.py upload testfile.bin

> **Catatan Metadata**: Saat proses *upload*, sistem kini secara otomatis mendeteksi ukuran file, menetapkan File ID, mencatat stempel waktu (*timestamp*), serta melacak rincian *node* penyimpanan sesuai dengan pembaruan Skema Metadata.

> **Catatan Immutability (Sifat File)**: File yang sudah di-*upload* ke dalam DFS bersifat statis (*immutable*). Artinya, Anda tidak bisa mengedit isi file secara langsung di dalam server penyimpanan. Jika ingin menambahkan teks/memodifikasi file, Anda harus men-*download*-nya terlebih dahulu ke komputer lokal, mengeditnya, lalu meng-*upload* ulang.
```

#### Contoh Upload File Asli (PDF / DOCX)
Karena sistem membaca *raw bytes*, Anda bebas meng-*upload* dokumen jenis apa pun selama filenya berada di dalam direktori klien.
```bash
# ini harus filenya di taro di folder mini-dfs-sim 
python client/client_cli.py upload proposal.pdf
python client/client_cli.py upload laporan.docx
```

### 2. List Files
```bash
# Lihat file yang sudah tersimpan
python client/client_cli.py list
```

### 3. Download File
```bash
# Buat direktori output
mkdir output_test

# Download dari DFS
python client/client_cli.py download testfile.bin --output output_test/


# Verifikasi kesamaan (Opsional, di luar docker atau di dalam jika ada tools diff)
diff testfile.bin output_test/testfile.bin
```

## Struktur Data Fisik
Anda dapat melihat potongan data (chunks) yang tersimpan secara fisik di host (komputer Anda) pada direktori:
- `storage_data/node_1/`
- `storage_data/node_2/`
- `storage_data/node_3/`

## Pemantauan (Opsional)
Skrip `utils/monitor.py` dapat dijalankan untuk melihat penggunaan memori:
```bash
python utils/monitor.py
```
