"""Server web Flask untuk TembakauGacor.

Alamat yang tersedia:
  /             beranda (dashboard): pengenalan tembakau Na-Oogst dan model air
  /simulasi     halaman simulasi interaktif
  /render.png   gambar tanaman hasil Pycairo
  /api/info     kondisi tanaman dan struktur scene graph (JSON)
  /api/fase     daftar lima fase (JSON)
  /api/data     data curah hujan BPS per kecamatan (JSON)

Jalankan dengan: python app.py, lalu buka http://127.0.0.1:5000
"""
import csv
import math
import os
from functools import lru_cache

from flask import Flask, Response, jsonify, render_template, request

from graphics.growth import ASUMSI, FASE, MAX_HUJAN, UMUR_MAKS, fase_dari_umur, hitung_kondisi
from graphics.renderer import info_scene, render_png

app = Flask(__name__)
DATA_CSV = os.path.join(os.path.dirname(__file__), "data", "iklim_jember.csv")


def ambil_angka(nama, bawaan, terkecil, terbesar):
    """Membaca angka dari alamat URL, misalnya ?hujan=120.

    Jika kosong, bukan angka, NaN, atau tak hingga, dipakai nilai bawaan.
    Hasilnya selalu dibatasi antara `terkecil` dan `terbesar`.
    """
    try:
        nilai = float(request.args.get(nama, bawaan))
    except (TypeError, ValueError):
        nilai = bawaan
    if not math.isfinite(nilai):
        nilai = bawaan
    return max(terkecil, min(terbesar, nilai))


def ambil_parameter():
    """Membaca fase, hujan, seed, dan tumbuh dari URL.

    Jika ada ?umur=70 (hari sejak sebar), fase dan tumbuh dihitung dari umur itu.
    Jika tidak, dipakai ?fase=2 dan ?tumbuh=0.5 (tumbuh 1 = bentuk penuh fase).
    """
    if "umur" in request.args:
        fase, tumbuh = fase_dari_umur(ambil_angka("umur", 0, 0, UMUR_MAKS))
    else:
        fase = int(ambil_angka("fase", 0, 0, len(FASE) - 1))
        tumbuh = ambil_angka("tumbuh", 1, 0, 1)
    hujan = ambil_angka("hujan", 100, 0, MAX_HUJAN)
    seed = int(ambil_angka("seed", 1, 0, 99999))
    # tumbuh dibulatkan 2 angka di belakang koma agar gambar yang sama bisa diambil dari cache
    return fase, hujan, seed, round(tumbuh, 2)


@lru_cache(maxsize=1)
def muat_data():
    """Membaca CSV curah hujan sekali saja, lalu disimpan di memori."""
    with open(DATA_CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# Contoh curah hujan (mm/bulan) untuk tabel "hubungan air dan stres" di beranda.
CONTOH_HUJAN = [0, 45, 70, 90, 180, 250, 315, 400, 450]
FASE_CONTOH = 2   # fase vegetatif dipakai sebagai contoh


@app.route("/")
def beranda():
    """Halaman pertama: dashboard pengenalan sebelum masuk ke simulasi."""
    # Isi tabel dihitung langsung dari model, jadi selalu sama dengan hasil simulasi.
    contoh = [hitung_kondisi(FASE_CONTOH, h) | {"hujan": h} for h in CONTOH_HUJAN]
    fase = [hitung_kondisi(i, 100) for i in range(len(FASE))]
    return render_template("beranda.html", asumsi=ASUMSI, contoh=contoh, fase=fase)


@app.route("/simulasi")
def simulasi():
    return render_template("simulasi.html", asumsi=ASUMSI, jumlah_fase=len(FASE))


@app.route("/render.png")
def render():
    fase, hujan, seed, tumbuh = ambil_parameter()
    gambar = render_png(fase, hujan, seed, tumbuh)
    return Response(gambar, mimetype="image/png", headers={"Cache-Control": "no-store"})


@app.route("/api/info")
def info():
    fase, hujan, seed, tumbuh = ambil_parameter()
    kondisi, jumlah_node, pohon = info_scene(fase, hujan, seed, tumbuh)
    return jsonify({"kondisi": kondisi, "jumlah_node": jumlah_node, "scene_graph": pohon})


@app.route("/api/fase")
def fase_list():
    daftar = []
    for i, f in enumerate(FASE):
        daftar.append({
            "no": i + 1, "nama": f["nama"], "hari": f["hari"], "ciri": f["ciri"],
            "umur": f["umur"],                                        # (mulai, akhir) hari sejak sebar
            "kebutuhan_air": hitung_kondisi(i, 0)["etc_skenario_mm"],   # ETc fase, mm per bulan
        })
    return jsonify(daftar)


@app.route("/api/data")
def data():
    try:
        return jsonify(muat_data())
    except (OSError, csv.Error):
        return jsonify({"error": "Data curah hujan tidak tersedia."}), 503


if __name__ == "__main__":
    # Mode debug hanya aktif jika variabel lingkungan FLASK_DEBUG=1
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=5000)
