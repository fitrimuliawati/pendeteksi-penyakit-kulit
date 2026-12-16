# pendeteksi-penyakit-kulit

Aplikasi web mobile-first untuk deteksi awal penyakit kulit berbasis Deep Learning (**TinyCLIP** + **DINOv2** — 31 jenis penyakit kulit) dalam Bahasa Indonesia.

## Fitur Utama
- **Deteksi Gambar Kulit** lewat **Kamera Langsung (WebRTC)** atau **Galeri** (JPG, PNG, WEBP, JXL).
- **Validasi 2 Tahap:**
  1. Mendeteksi **Bukan Gambar Kulit** dan **Kulit Sehat** (TinyCLIP).
  2. Mengklasifikasikan **31 jenis penyakit kulit** beserta 3 kemungkinan teratas (DINOv2).
- **Antarmuka Khusus Mobile** dengan navigasi **Beranda**, **Deteksi**, dan **Info**.

## Cara Menjalankan Lokal
```bash
pip install flask torch transformers pillow pillow-jxl-plugin
python app.py
```
Lalu buka `http://127.0.0.1:5000` di browser.

> **Disclaimer Medis:** Hasil ini hanya untuk skrining awal, bukan pengganti diagnosis resmi dokter spesialis kulit (Sp.DVE / Sp.KK).
