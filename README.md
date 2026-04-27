# 📊 Dashboard Insight Data Pendidikan Islam - Pusdatin Kemenag

Sistem informasi berbasis web untuk melakukan *monitoring* dan peramalan (*forecasting*) tren data pendidikan di lingkungan Kementerian Agama RI menggunakan metode **Double Exponential Smoothing (Holt)**.

## 🔑 Akses Login Aplikasi
Untuk masuk ke dalam sistem *dashboard*, silakan gunakan kredensial berikut:
- **Username:** `admin`
- **Password:** `admin123`

## ✨ Fitur Utama
- **Skala Prioritas:** Sistem dapat menampilkan urutan atau skala prioritas data pendidikan berdasarkan hasil analisis untuk mendukung pengambilan keputusan.
- **Forecasting (Peramalan):** Memproyeksikan jumlah data di masa depan (tren siswa/sekolah) menggunakan algoritma Holt.
- **Visualisasi Data Interaktif:** Menampilkan grafik tren pergerakan data secara *real-time* dan responsif.
- **Manajemen Data (CRUD):** Fitur bagi admin untuk mengelola (Create, Read, Update, Delete) data master secara terstruktur.
- **Export Laporan:** Kemudahan untuk mengunduh hasil rekapitulasi analisis ke dalam format dokumen.

## 💻 Teknologi yang Digunakan
- **Back-End:** Python, Flask (Microframework)
- **Front-End:** HTML5, CSS3, JavaScript, Bootstrap
- **Database:** MySQL
- **Data Analysis:** Pandas, Statsmodels

## 🚀 Cara Instalasi dan Menjalankan Project

Ikuti langkah-langkah berikut untuk menjalankan aplikasi ini di komputer lokal (Localhost):

### 1. Persiapan Database
1. Pastikan XAMPP (Apache & MySQL) sudah berjalan.
2. Buka phpMyAdmin (http://localhost/phpmyadmin).
3. Buat database baru dengan nama `dashboard_pusdatin` (sesuaikan dengan nama aslinya).
4. Import file `dashboard_pusdatin.sql` yang terdapat di dalam folder `database/` pada repositori ini.

### 2. Persiapan Aplikasi (Environment)
Buka terminal/command prompt, arahkan ke direktori project, lalu jalankan perintah:

```bash
# Clone repository ini
git clone [https://github.com/SilviaElgaAnggraini/dashboard-insight-pendidikan.git](https://github.com/SilviaElgaAnggraini/dashboard-insight-pendidikan.git)

# Masuk ke folder project
cd dashboard-insight-pendidikan

# Buat virtual environment (opsional tapi disarankan)
python -m venv venv

# Aktifkan virtual environment (Windows)
venv\Scripts\activate

# Install semua library yang dibutuhkan
pip install -r requirements.txt