"""
Aplikasi Web Pendeteksi Penyakit Kulit (Bahasa Indonesia)
Ringan, memproses gambar di memori, siap deploy ke Vercel & lokal.
"""

import os
import time
import traceback
from flask import Flask, redirect, render_template, request, send_from_directory, url_for
from edge_app import pred_from_bytes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # Maks 10 MB


@app.route("/")
@app.route("/api/index.py")
def index():
    return render_template("index.html", title="Beranda")


@app.route("/informasi")
def informasi():
    return render_template("informasi.html", title="Informasi Penyakit Kulit")


@app.route("/sw.js")
def service_worker():
    resp = send_from_directory(app.static_folder, "sw.js", mimetype="application/javascript")
    resp.headers["Service-Worker-Allowed"] = "/"
    return resp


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
        file_bytes = skin_image.read()
        result = pred_from_bytes(file_bytes)
        end = time.time()

        return render_template(
            "uploaded.html",
            title="Hasil Analisis",
            status=result["status"],
            predictions=result["disease"],
            acc=f"{result['accuracy']:.2f}%",
            summary=result["summary"],
            top3=result["top3"],
            img_data_uri=result["img_data_uri"],
            time_diff=f"{end - start:.2f}",
        )
    except Exception as exc:
        traceback.print_exc()
        return (
            f"<div style='font-family:sans-serif;max-width:420px;margin:40px auto;padding:20px;'>"
            f"<h3>Gagal menganalisis gambar</h3>"
            f"<p>Pastikan file yang diunggah adalah gambar valid (JPG/PNG/WEBP).</p>"
            f"<p style='color:#64748b;font-size:13px;'>Detail: {exc}</p>"
            f"<p><a href='/static/upload.html'>Kembali ke halaman unggah</a></p>"
            f"</div>",
            400,
        )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"
    print(f"Menjalankan server di http://{host}:{port}", flush=True)
    app.run(host=host, port=port, debug=False)
