"""Model pertumbuhan: mengubah curah hujan menjadi kondisi tanaman.

Alur perhitungannya:
1. Kebutuhan air tanaman (ETc) = Kc fase x ET0 sebulan.
2. Faktor air = hujan / ETc, dibatasi 0 sampai 1.
   Makin kecil faktor air, makin besar stres kering.
3. Hujan di atas 180 mm mulai memberi stres basah, penuh pada 450 mm.
4. Vigor (kesehatan tanaman) = 1 - stres terbesar.

Semua angka di sini adalah ASUMSI simulasi, bukan hasil pengukuran lapangan.
Penjelasan sumber angka ada di docs/validasi_parameter.md.
"""
from .util import clamp

# Batas teknis curah hujan yang diterima server (mm per bulan).
MAX_HUJAN = 5000.0

# Asumsi model air. Nilai ini juga ditampilkan di halaman web.
ASUMSI = {
    "eto_mm_hari": 4.0,           # ET0: penguapan acuan, mm per hari (asumsi)
    "hari_bulan": 30,             # satu bulan dianggap 30 hari
    "ambang_hujan_basah": 180.0,  # mulai stres basah (mm/bulan)
    "batas_hujan_basah": 450.0,   # stres basah penuh (mm/bulan)
    "ky_musim_fao": 0.9,          # hanya referensi FAO, tidak dipakai dalam rumus
}

# Data lima fase pertumbuhan. Arti setiap kunci:
#   iterasi           : berapa kali aturan L-system diulang (1 iterasi = 2 daun)
#   tinggi_dasar      : tinggi batang dalam piksel sebelum diskalakan
#   panjang_daun_maks : panjang daun terbesar dalam piksel
#   bunga             : ukuran bunga (0 = tidak berbunga)
#   kuning_bawah      : jumlah daun terbawah yang menguning alami (siap panen)
#   tebal             : tebal batang di pangkal (piksel)
#   skala             : pembesaran gambar tanaman (bibit diperbesar agar terlihat)
#   akar              : ukuran akar relatif (0 sampai 1)
#   kc                : koefisien tanaman FAO untuk menghitung kebutuhan air
#   layu_awal         : kelayuan bawaan fase (pindah tanam mudah layu)
#   umur              : (hari mulai, hari akhir) dihitung sejak benih disebar.
#                       Persemaian 40 hari, jadi 0 hari setelah tanam (HST) = hari ke-40.
FASE = [
    {
        "nama": "Persemaian",
        "hari": "0-40 hari sebar",
        "ciri": "Bibit kecil dengan beberapa helai daun",
        "iterasi": 2, "tinggi_dasar": 28, "panjang_daun_maks": 36, "bunga": 0.0,
        "kuning_bawah": 0, "tebal": 3, "skala": 2.0, "akar": 0.18, "kc": 0.35, "layu_awal": 0.0,
        "umur": (0, 40),
    },
    {
        "nama": "Pindah tanam",
        "hari": "0-14 hari setelah tanam",
        "ciri": "Bibit baru di lahan, daun masih kecil dan mudah layu",
        "iterasi": 3, "tinggi_dasar": 46, "panjang_daun_maks": 54, "bunga": 0.0,
        "kuning_bawah": 0, "tebal": 4, "skala": 1.6, "akar": 0.3, "kc": 0.35, "layu_awal": 0.5,
        "umur": (40, 55),
    },
    {
        "nama": "Vegetatif",
        "hari": "15-45 hari setelah tanam",
        "ciri": "Batang meninggi, daun makin banyak dan lebar",
        "iterasi": 8, "tinggi_dasar": 175, "panjang_daun_maks": 92, "bunga": 0.0,
        "kuning_bawah": 0, "tebal": 6, "skala": 1.0, "akar": 0.65, "kc": 0.75, "layu_awal": 0.0,
        "umur": (55, 85),
    },
    {
        "nama": "Pembungaan dan pemangkasan",
        "hari": "45-65 hari setelah tanam",
        "ciri": "Bunga muncul di pucuk, lalu pucuk dipangkas",
        "iterasi": 12, "tinggi_dasar": 262, "panjang_daun_maks": 110, "bunga": 0.9,
        "kuning_bawah": 0, "tebal": 7, "skala": 1.0, "akar": 0.9, "kc": 1.1, "layu_awal": 0.0,
        "umur": (85, 105),
    },
    {
        "nama": "Pemasakan dan panen daun",
        "hari": "65-110 hari setelah tanam",
        "ciri": "Daun bawah menguning dan siap dipetik bertahap",
        "iterasi": 12, "tinggi_dasar": 255, "panjang_daun_maks": 106, "bunga": 0.0,
        "kuning_bawah": 6, "tebal": 7, "skala": 1.0, "akar": 1.0, "kc": 0.9, "layu_awal": 0.1,
        "umur": (105, 150),
    },
]


# Bentuk awal sebelum fase persemaian: kecambah kecil dengan dua daun.
KECAMBAH = dict(FASE[0], iterasi=1, tinggi_dasar=6, panjang_daun_maks=8, tebal=1.5, akar=0.03)

# Umur tanaman paling tua di simulasi (akhir fase pemasakan), hari sejak sebar
UMUR_MAKS = FASE[-1]["umur"][1]

# Angka di FASE yang ikut berubah sedikit demi sedikit saat animasi tumbuh.
KUNCI_TUMBUH = ("tinggi_dasar", "panjang_daun_maks", "bunga", "tebal", "skala", "akar")


def lerp(a, b, t):
    """Interpolasi linear: t = 0 menghasilkan a, t = 1 menghasilkan b, di antaranya bertahap."""
    return a + (b - a) * t


def fase_antara(fase, tumbuh):
    """Bentuk tanaman di antara fase sebelumnya dan fase ini, untuk animasi tumbuh.

    tumbuh = 0 : bentuk fase sebelumnya (untuk fase pertama: kecambah)
    tumbuh = 1 : bentuk fase ini
    Contoh: fase 2 dengan tumbuh 0.5 -> setengah jalan dari pindah tanam ke vegetatif.
    """
    nomor = int(clamp(fase, 0, len(FASE) - 1))
    akhir = FASE[nomor]
    t = clamp(float(tumbuh), 0.0, 1.0)
    if t >= 1:
        return akhir
    awal = FASE[nomor - 1] if nomor > 0 else KECAMBAH

    hasil = dict(akhir)
    for kunci in KUNCI_TUMBUH:
        hasil[kunci] = lerp(awal[kunci], akhir[kunci], t)
    # Jumlah ruas dan daun harus bilangan bulat, jadi dibulatkan.
    hasil["iterasi"] = round(lerp(awal["iterasi"], akhir["iterasi"], t))
    hasil["kuning_bawah"] = round(lerp(awal["kuning_bawah"], akhir["kuning_bawah"], t))
    return hasil


def fase_dari_umur(umur):
    """Mengubah umur tanaman (hari sejak sebar) menjadi (nomor fase, tumbuh 0-1).

    Contoh: umur 70 berada di fase vegetatif (55-85), tumbuh = (70 - 55) / 30 = 0.5
    Umur tepat di akhir fase (misalnya 40) masih masuk fase itu dengan tumbuh = 1.
    """
    for nomor, data_fase in enumerate(FASE):
        mulai, akhir = data_fase["umur"]
        if umur <= akhir or nomor == len(FASE) - 1:
            return nomor, clamp((umur - mulai) / (akhir - mulai), 0.0, 1.0)


def tentukan_kategori(vigor):
    """Mengubah vigor (0-1) menjadi kategori yang mudah dibaca."""
    if vigor >= 0.75:
        return "Baik"
    if vigor >= 0.45:
        return "Sedang"
    return "Rendah"


def buat_catatan(nomor_fase, data_fase, kebutuhan_air, stres_kering, stres_basah, vigor):
    """Menyusun kalimat penjelasan yang tampil di bawah hasil simulasi."""
    catatan = [
        f"Kc FAO {data_fase['kc']:.2f}; ETc skenario {kebutuhan_air:.0f} mm per 30 hari "
        f"(ET0 asumsi {ASUMSI['eto_mm_hari']:.1f} mm/hari)."
    ]
    if stres_kering > 0:
        catatan.append("Hujan kurang dari kebutuhan air skenario; bukan pengukuran stres aktual.")
    elif stres_basah > 0:
        catatan.append("Hujan tinggi: tekanan basah visual berdasarkan ambang asumsi, bukan model drainase.")
    else:
        catatan.append("Tidak ada tekanan air pada skenario ini; bukan jaminan kondisi tanaman aktual.")

    if nomor_fase == 1 and vigor < 0.6:
        catatan.append("Kelayuan pindah tanam merupakan parameter visual.")
    if nomor_fase == 4 and stres_basah > 0:
        catatan.append("Pada pemasakan daun, hujan berlebih dapat memengaruhi pemasakan; mutu daun tidak dihitung.")
    return catatan


def hitung_kondisi(fase, hujan):
    """Menghitung kondisi tanaman untuk satu fase dan satu nilai curah hujan.

    fase  : nomor fase 0 sampai 4
    hujan : curah hujan dalam mm per bulan
    Hasilnya berupa dictionary yang juga dikirim ke browser lewat /api/info.
    """
    # 1. Rapikan masukan agar selalu berada di rentang yang benar.
    nomor_fase = int(clamp(fase, 0, len(FASE) - 1))
    data_fase = FASE[nomor_fase]
    hujan = clamp(float(hujan), 0, MAX_HUJAN)

    # 2. Kebutuhan air tanaman dalam sebulan: ETc = Kc x ET0.
    et0_sebulan = ASUMSI["eto_mm_hari"] * ASUMSI["hari_bulan"]
    kebutuhan_air = data_fase["kc"] * et0_sebulan

    # 3. Stres kering: makin sedikit hujan dibanding kebutuhan, makin besar stresnya.
    faktor_air = clamp(hujan / kebutuhan_air, 0.0, 1.0)
    stres_kering = 1.0 - faktor_air

    # 4. Stres basah: naik lurus dari 0 (pada 180 mm) sampai 1 (pada 450 mm).
    ambang = ASUMSI["ambang_hujan_basah"]
    batas = ASUMSI["batas_hujan_basah"]
    stres_basah = clamp((hujan - ambang) / (batas - ambang), 0.0, 1.0)

    # 5. Vigor ditentukan oleh stres yang paling besar.
    vigor = 1.0 - max(stres_kering, stres_basah)
    kategori = tentukan_kategori(vigor)
    kelayuan = clamp(data_fase["layu_awal"] + 0.9 * (1 - vigor), 0, 1)

    # Nama kunci di bawah dipakai oleh static/app.js, jadi jangan diganti sembarangan.
    return {
        "fase": nomor_fase,
        "nama": data_fase["nama"],
        "hari": data_fase["hari"],
        "ciri": data_fase["ciri"],
        "faktor_air": round(faktor_air, 3),
        "kc": data_fase["kc"],
        "eto_skenario_mm": et0_sebulan,
        "etc_skenario_mm": round(kebutuhan_air, 2),
        "model_air": "fao_kc_skenario_bulanan",
        "vigor": round(vigor, 3),
        "stres_kering": round(stres_kering, 3),
        "stres_basah": round(stres_basah, 3),
        "stres": round(1 - vigor, 3),
        "indeks_kondisi": int(round(100 * vigor)),
        "jumlah_daun": 2 * data_fase["iterasi"],   # setiap iterasi L-system menambah 2 daun
        "mutu": kategori,
        "kategori_simulasi": kategori,
        "wilt": round(kelayuan, 3),                # wilt = kelayuan (0 segar, 1 sangat layu)
        "catatan": buat_catatan(nomor_fase, data_fase, kebutuhan_air, stres_kering, stres_basah, vigor),
    }
