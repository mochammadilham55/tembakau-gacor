"""Merakit seluruh adegan (scene graph) dan mengubahnya menjadi gambar PNG."""
import io
from functools import lru_cache

import cairo

from .growth import FASE, hitung_kondisi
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


def bangun_scene(fase, hujan, seed):
    """Menyusun pohon scene graph. Urutan add() = urutan menggambar (belakang ke depan).

    Lahan
     |- Langit, Tanah, Akar
     |- Polibag (khusus persemaian)
     |- Tanaman (ruas, cabang, daun, bunga)
     |- Cuaca (paling depan)
    """
    kondisi = hitung_kondisi(fase, hujan)
    data_fase = FASE[kondisi["fase"]]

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


# lru_cache menyimpan 16 gambar terakhir, jadi permintaan yang sama tidak dirender ulang.
@lru_cache(maxsize=16)
def render_png(fase, hujan, seed=1):
    """Menggambar adegan dengan Pycairo dan mengembalikan isi file PNG (bytes)."""
    lahan, _ = bangun_scene(fase, hujan, seed)
    permukaan = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)   # kanvas kosong di memori
    ctx = cairo.Context(permukaan)                               # "kuas" untuk menggambar
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    lahan.render(ctx)                                            # gambar seluruh pohon
    buffer = io.BytesIO()
    permukaan.write_to_png(buffer)
    return buffer.getvalue()


def info_scene(fase, hujan, seed=1):
    """Mengembalikan kondisi tanaman, jumlah node, dan struktur scene graph."""
    lahan, kondisi = bangun_scene(fase, hujan, seed)
    return kondisi, lahan.count(), lahan.to_dict(max_depth=32)
