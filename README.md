# Sistem Pemesanan Tiket Travel & Bus (CLI)

Aplikasi berbasis **Command Line Interface (CLI)** yang dibangun menggunakan bahasa pemrograman **Python** untuk mengelola operasional pemesanan tiket travel dan bus secara terstruktur. Proyek ini menerapkan arsitektur modular berlapis (*Layered Architecture*) dengan penyimpanan data lokal berbasis **JSON** serta fitur ekspor laporan ke **CSV** dan E-Ticket ke **TXT**.

---

## Fitur Utama

### 1. Autentikasi & Hak Akses (*Role-Based Access Control*)
* **Registrasi Pelanggan:** Pendaftaran akun baru dengan validasi format email dan keunikan *username*.
* **Login Aman:** Hashing kata sandi menggunakan algoritma `PBKDF2-HMAC-SHA256` dengan *random salt* serta pemisahan hak akses antara **Admin** dan **Pelanggan**.

### 2. Modul Admin
* **Admin Dashboard:** Ringkasan metrik *real-time* (total rute aktif, jadwal aktif, total transaksi, jumlah tiket terjual, dan total pendapatan bersih).
* **Manajemen Data Rute (CRUD):** Tambah, lihat, ubah, dan nonaktifkan rute perjalanan (*soft delete*) agar riwayat transaksi lama tetap aman.
* **Manajemen Jadwal Keberangkatan (CRUD):** Pengaturan armada, waktu keberangkatan, harga tiket, serta proteksi kapasitas kursi agar tidak lebih kecil dari kursi yang sudah dipesan.
* **Monitoring Transaksi:** Melihat seluruh riwayat pemesanan pelanggan beserta status pembayaran dan pembatalannya.
* **Laporan Pendapatan & Statistik:** Rekapitulasi pendapatan keseluruhan, filter laporan berdasarkan rentang tanggal, pemeringkatan rute terpopuler, dan **ekspor laporan ke file `.csv`**.

### 3. Modul Pelanggan (*Customer*)
* **Pencarian Jadwal:** Filter jadwal perjalanan berdasarkan kota asal, kota tujuan, dan tanggal keberangkatan.
* **Pemilihan Kursi Visual:** Tampilan denah kursi interaktif di terminal (format `2 kiri - lorong - 2 kanan`) dengan indikator kursi tersedia (`[01]`) dan terisi (`[XX]`), serta validasi anti-*double booking*.
* **Kode Promo & Simulasi Pembayaran:** Dukungan diskon persentase maupun nominal tetap (`HEMAT10`, `TRAVEL20`) serta simulasi pembayaran melalui *Transfer Bank*, *E-Wallet*, dan *Tunai*.
* **E-Ticket Digital:** Pencetakan rincian tiket di terminal dan ekspor otomatis ke file `.txt` pada direktori `output/tickets/`.
* **Pembatalan Pemesanan:** Pembatalan tiket aktif sebelum jadwal keberangkatan yang otomatis mengembalikan ketersediaan kursi.

---

## Struktur Direktori Proyek

```text
travel_booking_system/
├── main.py                     # Entry point utama & inisialisasi data awal (seeding)
├── config.py                   # Konstanta global, path file, & format tanggal
├── README.md                   # Dokumentasi proyek
├── app/                        # Layer Presentasi (Antarmuka Menu CLI)
│   ├── menu.py                 # Menu utama & logout
│   ├── auth_menu.py            # Form login & registrasi
│   ├── admin_menu.py           # Dashboard & sub-menu Admin
│   └── customer_menu.py        # Dashboard & alur pemesanan Pelanggan
├── services/                   # Layer Logika Bisnis & Validasi
│   ├── auth_service.py         # Autentikasi & manajemen sesi
│   ├── route_service.py        # Logika CRUD rute
│   ├── schedule_service.py     # Logika CRUD & pencarian jadwal
│   ├── seat_service.py         # Denah visual & validasi kursi
│   ├── promo_service.py        # Validasi & kalkulasi kode promo
│   ├── payment_service.py      # Kalkulasi tagihan & validasi pembayaran
│   ├── booking_service.py      # Transaksi pemesanan & pembatalan tiket
│   └── report_service.py       # Statistik pendapatan & ekspor CSV
├── repositories/               # Layer Akses Data (CRUD JSON)
│   ├── user_repository.py
│   ├── route_repository.py
│   ├── schedule_repository.py
│   ├── booking_repository.py
│   └── promo_repository.py
├── utils/                      # Modul Utilitas Pendukung
│   ├── storage.py              # Operasi baca/tulis JSON aman (atomic write)
│   ├── security.py             # Hashing & verifikasi password
│   ├── validators.py           # Validasi input pengguna
│   ├── formatter.py            # Pemformatan Rupiah & tabel CLI
│   └── ticket_printer.py       # Generator & eksportir E-Ticket (.txt)
├── data/                       # Penyimpanan database lokal JSON (otomatis dibuat)
└── output/                     # Hasil ekspor laporan CSV & E-Ticket TXT
    └── tickets/
```

---

## Prasyarat & Cara Menjalankan

### Prasyarat
* **Python 3.8** atau versi lebih baru.
* Tidak memerlukan pustaka eksternal (*100% Python Standard Library*).

### Langkah Menjalankan Aplikasi
1. Buka terminal dan arahkan ke direktori proyek:
   ```bash
   cd travel_booking_system
   ```
2. Jalankan file utama program:
   ```bash
   python main.py
   ```
   *(Catatan: Pada beberapa distribusi Linux/macOS, gunakan `python3 main.py`)*

---

## Akun & Kode Promo Demo

Saat pertama kali dijalankan, sistem akan otomatis menyiapkan akun Admin dan beberapa kode promo aktif:

### Akun Login
| Peran (*Role*) | Username | Password | Keterangan |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` | Akun bawaan sistem |
| **Pelanggan** | `budi` | `1234` | Akun demo (jika menjalankan skrip *seeding* data) |

### Kode Promo Aktif
* `HEMAT10`: Diskon **10%** (Maksimal potongan Rp50.000, minimal transaksi Rp100.000).
* `TRAVEL20`: Potongan langsung **Rp20.000** (Minimal transaksi Rp150.000).