"""
Aplikasi Web Pendeteksi Penyakit Kulit (Bahasa Indonesia)
Diadaptasi dari denilgabani/skin-disease-detection-edge
"""

import os
import threading
import time
import traceback
from flask import Flask, redirect, render_template, request, url_for
from PIL import Image
try:
    import pillow_jxl  # noqa: F401
except ImportError:
    pass
from werkzeug.utils import secure_filename
from edge_app import get_model, pred_at_edge

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True

UPLOAD_FOLDER = os.path.join("static", "data")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html", title="Beranda")


@app.route("/upload")
def upload_page():
    return redirect(url_for("static", filename="upload.html"))


@app.route("/uploaded", methods=["GET", "POST"])
def upload_file():
    if request.method != "POST":
        return redirect(url_for("upload_page"))

    skin_image = request.files.get("file")
    if not skin_image or not skin_image.filename:
        return redirect(url_for("upload_page"))

    start = time.time()
    try:
        raw_name = secure_filename(skin_image.filename)
        if not raw_name:
            raw_name = f"upload_{int(start)}.jpg"
        filename = f"{int(start)}_{raw_name}"
        path = os.path.join(UPLOAD_FOLDER, filename)
        skin_image.save(path)

        # Konversi format seperti .jxl ke .jpg agar bisa tampil di semua browser
        if filename.lower().endswith(".jxl"):
            jpg_filename = os.path.splitext(filename)[0] + ".jpg"
            jpg_path = os.path.join(UPLOAD_FOLDER, jpg_filename)
            with Image.open(path) as img:
                img.convert("RGB").save(jpg_path, format="JPEG", quality=92)
            filename = jpg_filename
            path = jpg_path

        result = pred_at_edge(path)
        end = time.time()

        return render_template(
            "uploaded.html",
            title="Hasil Analisis",
            status=result["status"],
            predictions=result["disease"],
            acc=f"{result['accuracy']:.2f}%",
            top3=result["top3"],
            img_file=filename,
            time_diff=f"{end - start:.2f}",
        )
    except Exception as exc:
        traceback.print_exc()
        return (
            f"<h3>Gagal menganalisis gambar</h3>"
            f"<p>Pastikan file yang diunggah adalah gambar valid (JPG/PNG/WEBP).</p>"
            f"<p>Detail error: {exc}</p>"
            f"<p><a href='/static/upload.html'>Kembali ke halaman unggah</a></p>",
            400,
        )


# Mulai muat model di background saat gunicorn/server menyala
threading.Thread(target=get_model, daemon=True).start()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"
    print(f"Menjalankan server di http://{host}:{port}", flush=True)
    app.run(host=host, port=port, debug=False)
