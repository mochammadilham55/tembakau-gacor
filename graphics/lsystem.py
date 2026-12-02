"""L-system: cara membuat bentuk tanaman dari aturan penggantian huruf.

Arti huruf:
  F  = gambar satu ruas batang
  L  = gambar satu daun
  +  = belok ke kanan,  - = belok ke kiri
  [  = simpan posisi,   ] = kembali ke posisi yang disimpan
  A  = titik tumbuh (pucuk); di akhir diganti M (bunga) atau dihapus
"""

# Setiap kali diulang, A diganti dengan dua ruas batang, dua daun, dan A baru.
ATURAN = {"A": "F[+L]F[-L]A"}


def ekspansi(aksioma, aturan, iterasi):
    """Mengganti setiap huruf sesuai aturan sebanyak `iterasi` kali.

    Contoh: ekspansi("A", ATURAN, 2)
      iterasi 1: F[+L]F[-L]A
      iterasi 2: F[+L]F[-L]F[+L]F[-L]A
    """
    hasil = aksioma
    for _ in range(iterasi):
        hasil_baru = ""
        for huruf in hasil:
            # Huruf yang tidak punya aturan tetap seperti semula.
            hasil_baru += aturan.get(huruf, huruf)
        hasil = hasil_baru
    return hasil


def string_tembakau(iterasi, ada_bunga):
    """Membuat string L-system tanaman tembakau untuk satu fase."""
    hasil = ekspansi("A", ATURAN, iterasi)
    if ada_bunga:
        return hasil.replace("A", "M")   # pucuk menjadi bunga
    return hasil.replace("A", "")        # pucuk tidak digambar
