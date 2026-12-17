"""
Pendeteksi Penyakit Kulit berbasis Gemini Vision API (Ringan & Siap Vercel)
Mendeteksi:
1. Bukan Gambar Kulit
2. Kulit Sehat
3. Indikasi Penyakit Kulit + 3 Kemungkinan Teratas (Bahasa Indonesia)
"""

import base64
import io
import json
import os
import requests
from PIL import Image

try:
    import pillow_jxl  # noqa: F401
except ImportError:
    pass

MODELS = [
    "gemini-3.1-flash-lite-preview",
    "gemini-flash-lite-latest",
]

PROMPT = """Kamu adalah asisten skrining awal dermatologi berbasis visual.
Analisis gambar yang diberikan dan kembalikan HANYA JSON valid (tanpa markdown) dengan struktur persis berikut:
{
  "status": "not_skin" | "healthy" | "disease",
  "disease": "string",
  "accuracy": number,
  "summary": "string",
  "top3": [
    {"label": "string", "prob": number},
    {"label": "string", "prob": number},
    {"label": "string", "prob": number}
  ]
}

Aturan ketat:
1. Jika gambar BUKAN kulit manusia (misalnya bunga, ilustrasi, bangunan, benda, hewan, makanan, teks, pemandangan):
   - status = "not_skin"
   - disease = "Bukan Gambar Kulit"
   - accuracy = angka 85-99
   - summary = "Gambar yang diunggah tidak terdeteksi sebagai kulit manusia."
   - top3 = []
2. Jika gambar adalah kulit manusia yang terlihat SEHAT / normal / mulus tanpa ruam, luka, lenting, bercak penyakit, atau lesi mencolok:
   - status = "healthy"
   - disease = "Kulit Sehat"
   - accuracy = angka 80-98
   - summary = "Kulit terlihat sehat dan normal, tidak tampak tanda penyakit kulit yang jelas."
   - top3 = []
3. Jika gambar adalah kulit manusia yang menunjukkan indikasi kelainan/penyakit kulit (misalnya Herpes Simpleks/Zoster, Jerawat/Acne, Kurap/Tinea Korporis, Psoriasis, Eksim/Dermatitis, Impetigo, Melanoma, Karsinoma, Kusta, Biduran, Panu, dll.):
   - status = "disease"
   - disease = nama penyakit paling mungkin dalam Bahasa Indonesia (format: "Nama Indonesia (Istilah Medis)")
   - accuracy = estimasi tingkat keyakinan 40-98 (sesuai kejelasan visual)
   - summary = 1-2 kalimat singkat dalam Bahasa Indonesia mengenai ciri visual yang tampak (bukan diagnosis resmi).
   - top3 = tepat 3 kemungkinan teratas urut dari prob tertinggi ke terendah, dengan top3[0].label == disease dan top3[0].prob == accuracy.
"""


def _get_api_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    # Fallback baca .env lokal saat pengembangan
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GEMINI_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def prepare_image_jpeg_b64(file_bytes):
    """Konversi gambar apa pun (JPG/PNG/WEBP/JXL) ke JPEG base64 max 1024px."""
    with Image.open(io.BytesIO(file_bytes)) as img:
        rgb = img.convert("RGB")
        rgb.thumbnail((1024, 1024))
        buf = io.BytesIO()
        rgb.save(buf, format="JPEG", quality=88)
        jpg_bytes = buf.getvalue()
    return base64.b64encode(jpg_bytes).decode("ascii")


def pred_from_bytes(file_bytes):
    api_key = _get_api_key()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY belum diatur. Tambahkan GEMINI_API_KEY di Environment Variables Vercel atau file .env lokal."
        )

    b64_img = prepare_image_jpeg_b64(file_bytes)
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": PROMPT},
                    {"inlineData": {"mimeType": "image/jpeg", "data": b64_img}},
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
        },
    }

    last_err = None
    for model_name in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        try:
            resp = requests.post(url, json=payload, timeout=25)
            if resp.status_code != 200:
                last_err = f"HTTP {resp.status_code}: {resp.text[:200]}"
                continue

            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            # Bersihkan jika model membungkus dengan ```json
            if text.startswith("```"):
                text = text.strip("`")
                if text.startswith("json"):
                    text = text[4:].strip()

            parsed = json.loads(text)
            status = parsed.get("status", "disease")
            if status not in ("not_skin", "healthy", "disease"):
                status = "disease"

            disease = str(parsed.get("disease") or "Tidak Diketahui")
            accuracy = float(parsed.get("accuracy") or 0.0)
            accuracy = max(0.0, min(100.0, round(accuracy, 2)))
            summary = str(parsed.get("summary") or "")
            raw_top3 = parsed.get("top3") if status == "disease" else []
            top3 = []
            if isinstance(raw_top3, list):
                for item in raw_top3[:3]:
                    if isinstance(item, dict) and item.get("label"):
                        top3.append(
                            {
                                "label": str(item["label"]),
                                "prob": max(0.0, min(100.0, round(float(item.get("prob", 0)), 2))),
                            }
                        )

            return {
                "status": status,
                "disease": disease,
                "accuracy": accuracy,
                "summary": summary,
                "top3": top3,
                "img_data_uri": f"data:image/jpeg;base64,{b64_img}",
            }
        except Exception as exc:
            last_err = str(exc)

    raise RuntimeError(f"Gagal menghubungi Gemini API: {last_err}")
