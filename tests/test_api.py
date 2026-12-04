"""Tes alamat-alamat server Flask (app.py)."""
import unittest

from app import app


class TesApi(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()   # browser tiruan untuk pengujian

    def test_info_tetap_berjalan_walau_masukan_aneh(self):
        for query in ("fase=99&hujan=NaN", "fase=2&hujan=1200", "fase=0&hujan=100", "fase=abc&hujan=abc"):
            jawaban = self.client.get("/api/info?" + query)
            self.assertEqual(jawaban.status_code, 200)
            self.assertIn("kategori_simulasi", jawaban.json["kondisi"])

    def test_render_menghasilkan_png(self):
        jawaban = self.client.get("/render.png?fase=4&hujan=100")
        self.assertEqual(jawaban.status_code, 200)
        self.assertTrue(jawaban.data.startswith(b"\x89PNG\r\n\x1a\n"))   # tanda awal file PNG

    def test_render_bingkai_animasi_tumbuh(self):
        for tumbuh in ("0", "0.5", "1", "abc", "9"):
            jawaban = self.client.get("/render.png?fase=2&hujan=100&tumbuh=" + tumbuh)
            self.assertEqual(jawaban.status_code, 200)

    def test_umur_menentukan_fase(self):
        jawaban = self.client.get("/api/info?umur=70&hujan=100")
        self.assertEqual(jawaban.json["kondisi"]["fase"], 2)   # umur 70 hari = vegetatif
        for umur in ("0", "40", "999", "abc"):
            self.assertEqual(self.client.get("/render.png?hujan=100&umur=" + umur).status_code, 200)

    def test_data_berisi_744_baris(self):
        jawaban = self.client.get("/api/data")
        self.assertEqual(jawaban.status_code, 200)
        self.assertEqual(len(jawaban.json), 744)   # 31 kecamatan x 12 bulan x 2 tahun

    def test_beranda_dan_simulasi(self):
        beranda = self.client.get("/")
        self.assertEqual(beranda.status_code, 200)
        self.assertIn(b'href="/simulasi"', beranda.data)   # ada tombol menuju simulasi
        self.assertIn(b"Brouwer", beranda.data)             # sumber dicantumkan
        simulasi = self.client.get("/simulasi")
        self.assertEqual(simulasi.status_code, 200)
        self.assertIn(b'id="gambarA"', simulasi.data)

    def test_daftar_lima_fase(self):
        jawaban = self.client.get("/api/fase")
        self.assertEqual(len(jawaban.json), 5)


if __name__ == "__main__":
    unittest.main()
