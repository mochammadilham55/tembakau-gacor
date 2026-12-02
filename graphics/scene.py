"""Scene graph: menyusun gambar sebagai pohon objek (node).

Setiap Node punya posisi (x, y), sudut putar (rot), dan skala (sx, sy).
Saat node digambar, transformasinya juga berlaku untuk semua anaknya.
Contoh: jika ruas batang diputar, daun yang menempel padanya ikut berputar.
"""


class Node:
    def __init__(self, name, x=0.0, y=0.0, rot=0.0, sx=1.0, sy=1.0, tip=(0.0, 0.0)):
        self.name = name          # nama node, tampil di struktur scene graph
        self.x, self.y = x, y     # pergeseran (translasi)
        self.rot = rot            # sudut putar dalam radian
        self.sx, self.sy = sx, sy # skala horizontal dan vertikal
        self.tip = tip            # titik ujung node, tempat anak-anaknya menempel
        self.children = []        # daftar node anak

    def add(self, child):
        """Menambahkan node anak, lalu mengembalikan anak itu."""
        self.children.append(child)
        return child

    def draw(self, ctx):
        """Menggambar bentuk node ini. Diisi oleh kelas turunan (Daun, Ruas, dan lain-lain)."""
        pass

    def render(self, ctx):
        """Menggambar node ini beserta semua anaknya."""
        ctx.save()                      # simpan keadaan gambar sebelum diubah
        ctx.translate(self.x, self.y)   # 1. geser
        ctx.rotate(self.rot)            # 2. putar
        ctx.scale(self.sx, self.sy)     # 3. skala
        self.draw(ctx)
        if self.children:
            ctx.translate(*self.tip)    # anak digambar mulai dari ujung node ini
            for child in self.children:
                child.render(ctx)
        ctx.restore()                   # kembalikan keadaan agar node lain tidak ikut berubah

    def count(self):
        """Menghitung jumlah node: node ini ditambah semua keturunannya."""
        jumlah = 1
        for child in self.children:
            jumlah += child.count()
        return jumlah

    def to_dict(self, max_depth=4, _level=0):
        """Mengubah pohon menjadi dictionary untuk ditampilkan di browser.

        Anak yang namanya sama digabung menjadi satu, lalu jumlahnya dicatat di "kali".
        """
        hasil = {"nama": self.name, "jumlah_node": self.count()}
        if _level < max_depth and self.children:
            kelompok = {}
            for child in self.children:
                kelompok.setdefault(child.name, []).append(child)
            hasil["anak"] = []
            for nama, anggota in kelompok.items():
                ringkasan = anggota[0].to_dict(max_depth, _level + 1)
                ringkasan["kali"] = len(anggota)
                hasil["anak"].append(ringkasan)
        return hasil
