"""Tes model pertumbuhan (graphics/growth.py) dan L-system."""
import unittest

from graphics.growth import FASE, KECAMBAH, fase_antara, fase_dari_umur, hitung_kondisi
from graphics.lsystem import ekspansi, ATURAN, string_tembakau

# Kc FAO tiap fase dan ET0 sebulan (4 mm/hari x 30 hari)
KC_FASE = (0.35, 0.35, 0.75, 1.10, 0.90)
ET0_SEBULAN = 120


class TesModelAir(unittest.TestCase):
    def test_hujan_nol_membuat_stres_kering(self):
        for nomor in range(len(FASE)):
            hasil = hitung_kondisi(nomor, 0)
            self.assertEqual(hasil["stres_kering"], 1.0)
            self.assertEqual(hasil["stres_basah"], 0.0)
            self.assertEqual(hasil["indeks_kondisi"], 0)

    def test_hujan_cukup_membuat_kondisi_terbaik(self):
        for nomor in range(len(FASE)):
            hasil = hitung_kondisi(nomor, 150)
            self.assertEqual(hasil["indeks_kondisi"], 100)
            self.assertEqual(hasil["kategori_simulasi"], "Baik")

    def test_kebutuhan_air_mengikuti_kc_fao(self):
        for nomor, kc in enumerate(KC_FASE):
            kebutuhan = kc * ET0_SEBULAN
            setengah = hitung_kondisi(nomor, kebutuhan / 2)
            self.assertAlmostEqual(setengah["etc_skenario_mm"], kebutuhan)
            self.assertEqual(setengah["stres_kering"], 0.5)   # hujan separuh kebutuhan
            self.assertEqual(hitung_kondisi(nomor, kebutuhan)["indeks_kondisi"], 100)

    def test_stres_basah_antara_180_dan_450_mm(self):
        for nomor in range(len(FASE)):
            self.assertEqual(hitung_kondisi(nomor, 180)["stres_basah"], 0.0)
            self.assertEqual(hitung_kondisi(nomor, 315)["stres_basah"], 0.5)   # tepat di tengah
            self.assertEqual(hitung_kondisi(nomor, 450)["stres_basah"], 1.0)
            self.assertEqual(hitung_kondisi(nomor, 1200)["stres_basah"], 1.0)

    def test_masukan_di_luar_batas_dirapikan(self):
        self.assertEqual(hitung_kondisi(99, 100)["fase"], len(FASE) - 1)
        self.assertEqual(hitung_kondisi(-5, 100)["fase"], 0)


class TesLSystem(unittest.TestCase):
    def test_contoh_ekspansi(self):
        self.assertEqual(ekspansi("A", ATURAN, 1), "F[+L]F[-L]A")
        self.assertEqual(ekspansi("A", ATURAN, 2), "F[+L]F[-L]F[+L]F[-L]A")

    def test_jumlah_daun_sama_dengan_huruf_L(self):
        for nomor, data_fase in enumerate(FASE):
            string = string_tembakau(data_fase["iterasi"], False)
            self.assertEqual(hitung_kondisi(nomor, 150)["jumlah_daun"], string.count("L"))

    def test_bunga_hanya_jika_diminta(self):
        self.assertIn("M", string_tembakau(3, True))
        self.assertNotIn("M", string_tembakau(3, False))
        self.assertNotIn("A", string_tembakau(3, False))


class TesAnimasiTumbuh(unittest.TestCase):
    def test_ujung_animasi_sama_dengan_fase(self):
        for nomor in range(1, len(FASE)):
            self.assertEqual(fase_antara(nomor, 1), FASE[nomor])
            self.assertEqual(fase_antara(nomor, 0)["tinggi_dasar"], FASE[nomor - 1]["tinggi_dasar"])
        self.assertEqual(fase_antara(0, 0)["iterasi"], KECAMBAH["iterasi"])

    def test_tanaman_makin_tinggi_dan_berdaun_saat_tumbuh(self):
        for nomor in range(3):   # persemaian, pindah tanam, vegetatif
            tinggi = [fase_antara(nomor, t / 10)["tinggi_dasar"] * fase_antara(nomor, t / 10)["skala"] for t in range(11)]
            daun = [fase_antara(nomor, t / 10)["iterasi"] for t in range(11)]
            self.assertEqual(tinggi, sorted(tinggi))
            self.assertEqual(daun, sorted(daun))


if __name__ == "__main__":
    unittest.main()


class TesUmurTanaman(unittest.TestCase):
    def test_umur_menjadi_fase_dan_tumbuh(self):
        self.assertEqual(fase_dari_umur(0), (0, 0.0))     # benih baru disebar
        self.assertEqual(fase_dari_umur(40), (0, 1.0))    # akhir persemaian
        self.assertEqual(fase_dari_umur(70), (2, 0.5))    # tengah fase vegetatif
        self.assertEqual(fase_dari_umur(150), (4, 1.0))   # akhir pemasakan

    def test_rentang_umur_fase_bersambung(self):
        for nomor in range(1, len(FASE)):
            self.assertEqual(FASE[nomor]["umur"][0], FASE[nomor - 1]["umur"][1])
