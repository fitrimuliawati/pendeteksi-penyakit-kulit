<p align="center">
  <img src="static/icons/logo-transparent.png" alt="Logo Bhakti Asih" width="160">
</p>

# DermaScan AI — Pendeteksi Penyakit Kulit (PWA)

Aplikasi web *mobile-first* dan **PWA (Progressive Web App)** untuk skrining awal kondisi kulit berbasis **Google Gemini Vision API**.

- **Live Demo:** https://pendeteksi-penyakit-kulit-sigma.vercel.app/

---

## Fitur Utama
- **Kamera Langsung (WebRTC) & Galeri:** Ambil foto langsung dari kamera HP/laptop (depan/belakang) atau unggah gambar dari galeri (`JPG`, `PNG`, `WEBP`, `JXL`).
- **Deteksi Cerdas 3 Status:**
  1. **Bukan Gambar Kulit** — Menolak gambar non-kulit (bunga, bangunan, ilustrasi, benda, dll.).
  2. **Kulit Sehat** — Menampilkan status hijau jika kulit terlihat sehat/normal.
  3. **Indikasi Penyakit Kulit** — Menampilkan prediksi utama, ringkasan ciri visual, dan **3 kemungkinan teratas** dalam Bahasa Indonesia.
- **PWA (Installable App):** Bisa di-install langsung ke layar utama HP Android & iOS layaknya aplikasi native.
- **Privasi Aman:** Foto diproses langsung di memori (*in-memory*), tidak disimpan permanen di server.

---

## Teknologi yang Digunakan
- **Backend:** Python, Flask, Pillow (`PIL`), Requests
- **AI Engine:** Google Gemini Vision API (`gemini-3.1-flash-lite-preview` dengan *fallback* `gemini-flash-lite-latest`)
- **Frontend:** HTML5 (Jinja2), CSS3 (*mobile-first*), JavaScript (WebRTC Camera & Service Worker)
- **Hosting:** Vercel Serverless (`vercel.json` + `api/index.py`)

---

## Cara Install & Menjalankan Secara Lokal

### 1. Prasyarat
- **Python 3.10+** sudah terpasang
- **Git** sudah terpasang
- **Gemini API Key** (bisa dibuat gratis di [Google AI Studio](https://aistudio.google.com/apikey))

### 2. Clone Repositori
```bash
git clone https://github.com/fitrimuliawati/pendeteksi-penyakit-kulit.git
cd pendeteksi-penyakit-kulit
```

### 3. (Opsional) Buat Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Dependensi
```bash
pip install -r requirements.txt
```
*(Opsional untuk dukungan file `.jxl` di lokal: `pip install pillow-jxl-plugin`)*

### 5. Konfigurasi API Key
Buat file `.env` di folder utama proyek, lalu isi dengan API key Gemini Anda:
```env
GEMINI_API_KEY=masukkan_api_key_gemini_anda_di_sini
```
> **Penting:** Jangan pernah meng-upload file `.env` ke GitHub (sudah otomatis diabaikan oleh `.gitignore`).

### 6. Jalankan Aplikasi
```bash
python app.py
```
Buka browser dan akses:
```
http://127.0.0.1:5000
```

---

## Cara Deploy ke Vercel (Gratis)
1. Push repositori ini ke akun GitHub Anda.
2. Buka [vercel.com/new](https://vercel.com/new) dan **Import** repositori `pendeteksi-penyakit-kulit`.
3. Buka bagian **Environment Variables**, lalu tambahkan:
   - **Key:** `GEMINI_API_KEY`
   - **Value:** *(API key Gemini Anda)*
4. Klik **Deploy** dan tunggu proses *build* selesai.

---

## Cara Install Sebagai Aplikasi (PWA) di HP
Buka URL website (HTTPS) di browser HP:
- **Android (Chrome):** Tekan tombol **Install Aplikasi ke Layar Utama** di Beranda, atau ketuk menu **⋮ → Install app / Tambahkan ke layar utama**.
- **iPhone (Safari):** Ketuk ikon **Share (↑)** → pilih **Add to Home Screen / Tambahkan ke Layar Utama**.

---

## Struktur Proyek
```text
pendeteksi-penyakit-kulit/
├── api/
│   └── index.py           # Entrypoint serverless Vercel
├── static/
│   ├── css/mobile-app.css # Stylesheet mobile-first
│   ├── icons/             # Ikon PWA (192x192, 512x512, apple-touch-icon)
│   ├── manifest.json      # Web App Manifest PWA
│   ├── sw.js              # Service Worker PWA
│   └── upload.html        # Halaman Deteksi (Kamera Langsung & Galeri)
├── templates/
│   ├── index.html         # Halaman Beranda
│   └── uploaded.html      # Halaman Hasil Analisis
├── app.py                 # Aplikasi Flask utama
├── edge_app.py            # Integrasi Gemini Vision API & pemrosesan gambar
├── requirements.txt       # Daftar library Python
└── vercel.json            # Konfigurasi routing Vercel
```

---

> **Disclaimer Medis:** Hasil ini hanya untuk skrining awal, bukan pengganti diagnosis resmi dokter spesialis kulit (Sp.DVE / Sp.KK).
