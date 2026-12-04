"""Merakit seluruh adegan (scene graph) dan mengubahnya menjadi gambar PNG."""
import io
from functools import lru_cache

import cairo

from .growth import fase_antara, hitung_kondisi
from .lingkungan import CX, GY, H, W, Akar, Cuaca, Langit, Tanah
from .scene import Node
from .tanaman import bangun_tanaman


class Polibag(Node):
    """Kantong plastik hitam tempat bibit pada fase persemaian."""

    def __init__(self):
        super().__init__("Polibag", x=CX, y=GY + 2)

    def draw(self, ctx):
        ctx.rectangle(-34, -6, 68, 22)
        ctx.set_source_rgb(0.27, 0.27, 0.3)
        ctx.fill()


def bangun_scene(fase, hujan, seed, tumbuh=1.0):
    """Menyusun pohon scene graph. Urutan add() = urutan menggambar (belakang ke depan).

    Lahan
     |- Langit, Tanah, Akar
     |- Polibag (khusus persemaian)
     |- Tanaman (ruas, cabang, daun, bunga)
     |- Cuaca (paling depan)

    tumbuh (0-1) dipakai animasi: bentuk tanaman di antara fase sebelumnya dan fase ini.
    """
    kondisi = hitung_kondisi(fase, hujan)
    data_fase = fase_antara(kondisi["fase"], tumbuh)

    lahan = Node("Lahan")
    lahan.add(Langit(hujan, seed))
    lahan.add(Tanah(hujan, seed))
    lahan.add(Akar(data_fase["akar"], kondisi["vigor"], seed))

    tanaman = bangun_tanaman(kondisi, data_fase, seed)
    tanaman.x, tanaman.y = CX, GY + 8      # tanam di tengah, tepat di permukaan tanah

    if kondisi["fase"] == 0:               # fase 0 = persemaian
        lahan.add(Polibag())
    lahan.add(tanaman)
    lahan.add(Cuaca(kondisi["stres"], hujan, seed))
    return lahan, kondisi


# lru_cache menyimpan 64 gambar terakhir (termasuk bingkai animasi tumbuh),
# jadi permintaan yang sama tidak dirender ulang.
@lru_cache(maxsize=64)
def render_png(fase, hujan, seed=1, tumbuh=1.0):
    """Menggambar adegan dengan Pycairo dan mengembalikan isi file PNG (bytes)."""
    lahan, _ = bangun_scene(fase, hujan, seed, tumbuh)
    permukaan = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)   # kanvas kosong di memori
    ctx = cairo.Context(permukaan)                               # "kuas" untuk menggambar
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    lahan.render(ctx)                                            # gambar seluruh pohon
    buffer = io.BytesIO()
    permukaan.write_to_png(buffer)
    return buffer.getvalue()


def info_scene(fase, hujan, seed=1, tumbuh=1.0):
    """Mengembalikan kondisi tanaman, jumlah node, dan struktur scene graph."""
    lahan, kondisi = bangun_scene(fase, hujan, seed, tumbuh)
    return kondisi, lahan.count(), lahan.to_dict(max_depth=32)
