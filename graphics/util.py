"""Fungsi bantu kecil yang dipakai di banyak file."""


def clamp(x, lo, hi):
    """Membatasi x agar tidak lebih kecil dari lo dan tidak lebih besar dari hi.

    Contoh: clamp(12, 0, 10) -> 10, clamp(-3, 0, 10) -> 0, clamp(5, 0, 10) -> 5
    """
    return max(lo, min(hi, x))


def lerp(a, b, t):
    """Nilai di antara a dan b. t = 0 menghasilkan a, t = 1 menghasilkan b."""
    return a + (b - a) * t


def rgb255(r, g, b):
    """Mengubah warna 0-255 (seperti di aplikasi gambar) ke skala 0-1 yang dipakai Cairo."""
    return (r / 255.0, g / 255.0, b / 255.0)


def mix(warna1, warna2, t):
    """Mencampur dua warna. t = 0 menghasilkan warna1, t = 1 menghasilkan warna2."""
    t = clamp(t, 0.0, 1.0)
    return tuple(lerp(a, b, t) for a, b in zip(warna1, warna2))
