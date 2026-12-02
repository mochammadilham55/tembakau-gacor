"""Objek tanaman: ruas batang, daun, dan bunga, serta perakitannya dari L-system."""
import math
import random

import cairo

from .lsystem import string_tembakau
from .scene import Node
from .util import clamp, mix, rgb255

# Warna dasar tanaman
HIJAU_PANGKAL = rgb255(66, 126, 50)    # hijau tua di pangkal daun
HIJAU_UJUNG = rgb255(124, 186, 80)     # hijau muda di ujung daun
KUNING = rgb255(214, 196, 92)          # daun menguning
COKLAT = rgb255(176, 150, 72)          # batang yang stres
HIJAU_BATANG = rgb255(70, 118, 48)
HIJAU_TANGKAI_BUNGA = rgb255(70, 120, 50)
MERAH_MUDA_BUNGA = rgb255(240, 150, 176)
KUNING_BENANG_SARI = rgb255(255, 230, 120)


class Ruas(Node):
    """Satu ruas batang berbentuk trapesium (bawah lebih lebar dari atas)."""

    def __init__(self, panjang, lebar_bawah, lebar_atas, warna, rot):
        # tip = (0, -panjang): anak ruas ini menempel di ujung atasnya.
        super().__init__("Ruas", rot=rot, tip=(0, -panjang))
        self.panjang = panjang
        self.lebar_bawah = lebar_bawah
        self.lebar_atas = lebar_atas
        self.warna = warna

    def draw(self, ctx):
        # Sumbu y Cairo mengarah ke bawah, jadi "ke atas" berarti y negatif.
        ctx.move_to(-self.lebar_bawah / 2, 0)
        ctx.line_to(-self.lebar_atas / 2, -self.panjang)
        ctx.line_to(self.lebar_atas / 2, -self.panjang)
        ctx.line_to(self.lebar_bawah / 2, 0)
        ctx.close_path()
        ctx.set_source_rgb(*self.warna)
        ctx.fill()


class Daun(Node):
    """Daun yang dibentuk dengan kurva Bezier dan diwarnai gradien."""

    def __init__(self, panjang, lengkung, kuning):
        super().__init__("Daun")
        self.panjang = panjang     # panjang daun (piksel)
        self.lengkung = lengkung   # seberapa jauh ujung daun melengkung ke samping
        self.kuning = kuning       # 0 = hijau, 1 = kuning

    def draw(self, ctx):
        L = self.panjang
        b = self.lengkung
        w = L * 0.42   # setengah lebar daun

        # 1. Siluet daun: dua kurva Bezier dari pangkal ke ujung, lalu kembali ke pangkal.
        ctx.move_to(0, 0)
        ctx.curve_to(w + b * .3, -L * .22, w * .95 + b * .8, -L * .68, b * 1.2, -L)
        ctx.curve_to(-w * .8 + b * .8, -L * .66, -w * .85 + b * .3, -L * .2, 0, 0)

        # 2. Isi daun dengan gradien dari pangkal (tua) ke ujung (muda).
        gradien = cairo.LinearGradient(0, 0, 0, -L)
        gradien.add_color_stop_rgb(0, *mix(HIJAU_PANGKAL, KUNING, self.kuning))
        gradien.add_color_stop_rgb(1, *mix(HIJAU_UJUNG, KUNING, self.kuning * 0.8))
        ctx.set_source(gradien)
        ctx.fill_preserve()   # isi, tetapi bentuknya disimpan untuk digaris tepi

        # 3. Garis tepi daun
        ctx.set_source_rgba(0, 0.1, 0, 0.22)
        ctx.set_line_width(1)
        ctx.stroke()

        # 4. Tulang daun utama
        ctx.set_source_rgba(0.95, 1, 0.85, 0.7)
        ctx.set_line_width(max(1.0, L / 55))
        ctx.move_to(0, 0)
        ctx.curve_to(b * .3, -L * .4, b * .8, -L * .75, b * 1.2, -L)
        ctx.stroke()

        # 5. Tulang daun cabang (hanya untuk daun yang cukup besar)
        if L > 40:
            ctx.set_source_rgba(0.95, 1, 0.85, 0.35)
            ctx.set_line_width(1)
            for t in (.25, .45, .65, .82):          # posisi di sepanjang tulang utama
                yy = -L * t
                xx = b * 1.2 * t * t
                for arah in (-1, 1):                 # kiri dan kanan
                    ctx.move_to(xx, yy)
                    ctx.line_to(xx + arah * w * .7 * (1 - t * .5), yy - L * .09)
                    ctx.stroke()


class Bunga(Node):
    """Malai bunga tembakau di pucuk: 9 tangkai, tiap tangkai berisi 4 kuntum."""

    def __init__(self, skala, seed):
        super().__init__("Bunga")
        self.skala = skala
        self.seed = seed

    def draw(self, ctx):
        acak = random.Random(self.seed)
        s = self.skala
        ujung_tangkai = []

        # 1. Gambar 9 tangkai yang menyebar seperti kipas ke atas.
        ctx.set_source_rgb(*HIJAU_TANGKAI_BUNGA)
        ctx.set_line_width(3 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(9):
            sudut = -math.pi / 2 + (i - 4) * .30
            panjang = (40 + acak.uniform(0, 22)) * s
            x = math.cos(sudut) * panjang
            y = math.sin(sudut) * panjang
            ctx.move_to(0, 0)
            ctx.curve_to(x * .3, y * .5, x * .8, y * .8, x, y)
            ctx.stroke()
            ujung_tangkai.append((x, y))

        # 2. Di sekitar setiap ujung tangkai, gambar 4 kuntum bunga.
        for x, y in ujung_tangkai:
            for k in range(4):
                fx = x + acak.uniform(-9, 9) * s
                fy = y + acak.uniform(-9, 6) * s
                # Kelopak: 5 lingkaran yang mengelilingi titik tengah
                for p in range(5):
                    a = p * 2 * math.pi / 5 + k
                    ctx.arc(fx + math.cos(a) * 4.4 * s, fy + math.sin(a) * 4.4 * s, 3.9 * s, 0, 2 * math.pi)
                    ctx.set_source_rgb(*MERAH_MUDA_BUNGA)
                    ctx.fill()
                # Benang sari di tengah
                ctx.arc(fx, fy, 2.2 * s, 0, 2 * math.pi)
                ctx.set_source_rgb(*KUNING_BENANG_SARI)
                ctx.fill()


def bangun_tanaman(kondisi, data_fase, seed):
    """Membaca string L-system huruf demi huruf dan menyusunnya menjadi scene graph.

    kondisi   : hasil hitung_kondisi() (vigor, stres, kelayuan)
    data_fase : satu elemen dari FASE di growth.py
    seed      : angka acak agar bentuk bisa diulang persis sama
    """
    acak = random.Random(seed)
    vigor = kondisi["vigor"]
    stres = kondisi["stres"]
    kelayuan = kondisi["wilt"]

    perintah = string_tembakau(data_fase["iterasi"], data_fase["bunga"] > 0)
    jumlah_ruas = max(1, perintah.count("F"))
    tinggi = data_fase["tinggi_dasar"] * (0.75 + 0.25 * vigor)   # tanaman stres lebih pendek
    panjang_ruas = tinggi / jumlah_ruas
    warna_batang = mix(HIJAU_BATANG, COKLAT, 0.5 * stres)

    akar_pohon = Node("Tanaman", sx=data_fase["skala"], sy=data_fase["skala"])
    node_sekarang = akar_pohon   # node tempat objek berikutnya ditempelkan
    tumpukan = []                # tempat menyimpan posisi saat bertemu "["
    sisi = 1                     # 1 = kanan, -1 = kiri
    ruas_ke = 0                  # jumlah ruas yang sudah digambar
    daun_ke = 0                  # jumlah daun yang sudah digambar

    for huruf in perintah:
        # posisi relatif di batang: 0 = pangkal, 1 = pucuk
        posisi = ruas_ke / max(1, jumlah_ruas - 1)

        if huruf == "F":
            # Ruas batang: makin ke atas makin kurus.
            lebar = data_fase["tebal"] * (1 - 0.5 * posisi)
            panjang = panjang_ruas * acak.uniform(0.95, 1.05)
            miring = acak.uniform(-0.03, 0.03) * (1 + 2 * stres)   # batang stres lebih bengkok
            ruas = Ruas(panjang, lebar * 1.1, lebar, warna_batang, miring)
            node_sekarang.add(ruas)
            node_sekarang = ruas
            ruas_ke += 1

        elif huruf in "+-":
            # Cabang: node tanpa gambar, hanya memutar arah daun. Daun layu lebih terkulai.
            sisi = 1 if huruf == "+" else -1
            sudut = sisi * (1.25 - 0.62 * posisi + kelayuan * 0.35) * acak.uniform(0.95, 1.05)
            cabang = Node("Cabang", rot=sudut)
            node_sekarang.add(cabang)
            node_sekarang = cabang

        elif huruf == "L":
            # Daun: paling besar di tengah batang, lebih kecil di pangkal dan pucuk.
            posisi_daun = (ruas_ke - 1) / max(1, jumlah_ruas - 1)
            panjang = data_fase["panjang_daun_maks"] \
                * (.45 + .55 * math.sin(math.pi * min(1, .2 + .8 * posisi_daun) * .9)) \
                * (1 - .3 * posisi_daun)
            panjang *= (0.6 + 0.4 * vigor) * acak.uniform(0.93, 1.07)   # tanaman stres berdaun kecil

            # Daun menguning karena stres air, atau alami (daun bawah pada fase panen).
            kuning_bawah = data_fase["kuning_bawah"]
            if kuning_bawah:
                kuning_alami = max(0.0, (kuning_bawah - daun_ke) / kuning_bawah)
            else:
                kuning_alami = 0.0
            kuning = clamp(0.55 * kondisi["stres_kering"] + 0.75 * kondisi["stres_basah"]
                           + kuning_alami * 0.85, 0, 1)

            lengkung = sisi * panjang * (.30 - .14 * posisi_daun + kelayuan * .15)
            node_sekarang.add(Daun(panjang, lengkung, kuning))
            daun_ke += 1

        elif huruf == "[":
            tumpukan.append((node_sekarang, sisi))     # simpan posisi
        elif huruf == "]":
            node_sekarang, sisi = tumpukan.pop()       # kembali ke posisi tersimpan
        elif huruf == "M":
            ukuran_bunga = data_fase["bunga"] * (0.6 + 0.4 * vigor)
            node_sekarang.add(Bunga(ukuran_bunga, seed + 7))

    return akar_pohon
