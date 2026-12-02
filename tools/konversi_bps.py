"""Mengubah tabel curah hujan BPS menjadi data/iklim_jember.csv yang dibaca aplikasi.

Tabel BPS berisi curah hujan per STASIUN. Skrip ini menghitung rata-rata semua
stasiun di setiap KECAMATAN untuk setiap bulan.

Cara memakai: python tools/konversi_bps.py
"""
import csv
import glob
import os
import re

FOLDER_PROYEK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLA_MASUKAN = os.path.join(FOLDER_PROYEK, "data", "bps", "bps_jember_curah_hujan_*.csv")
FILE_KELUARAN = os.path.join(FOLDER_PROYEK, "data", "iklim_jember.csv")
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]

# Susunan kolom tabel BPS:
#   kolom 0 = nomor kecamatan (hanya ada di baris pertama kecamatan)
#   kolom 1 = nama kecamatan
#   kolom 4 = nama stasiun
#   kolom 5 sampai 16 = curah hujan Januari sampai Desember
KOLOM_NOMOR, KOLOM_KECAMATAN, KOLOM_STASIUN = 0, 1, 4
KOLOM_JANUARI, KOLOM_SETELAH_DESEMBER = 5, 17


def baca_tabel(path):
    """Membaca satu file BPS.

    Hasilnya: ({kecamatan: [[12 nilai stasiun 1], [12 nilai stasiun 2], ...]}, [stasiun yang dilewati])
    """
    with open(path, encoding="utf-8-sig", newline="") as f:
        semua_baris = list(csv.reader(f))

    data = {}               # kecamatan -> {(nama stasiun, nilai): nilai}
    kecamatan = None        # kecamatan yang sedang dibaca
    dilewati = []

    for baris in semua_baris:
        # Lewati baris yang terlalu pendek atau benar-benar kosong (judul, catatan kaki).
        if len(baris) < KOLOM_SETELAH_DESEMBER:
            continue
        nomor = baris[KOLOM_NOMOR].strip()
        stasiun = baris[KOLOM_STASIUN].strip()
        if not nomor and not stasiun:
            continue

        # Baris yang punya nomor menandai awal kecamatan baru.
        if nomor.isdigit():
            kecamatan = baris[KOLOM_KECAMATAN].strip()
        if kecamatan is None or not stasiun:
            continue

        # Ambil 12 angka bulanan. Jika ada yang bukan angka, stasiun ini dilewati.
        try:
            nilai = [float(x) for x in baris[KOLOM_JANUARI:KOLOM_SETELAH_DESEMBER]]
        except ValueError:
            dilewati.append(f"{kecamatan}/{stasiun}")
            continue

        # Kunci (nama, nilai) membuat baris stasiun yang tercatat dua kali hanya dihitung sekali.
        stasiun_kecamatan = data.setdefault(kecamatan, {})
        stasiun_kecamatan.setdefault((stasiun, tuple(nilai)), nilai)

    hasil = {}
    for kec, stasiun_kecamatan in data.items():
        hasil[kec] = list(stasiun_kecamatan.values())
    return hasil, dilewati


def main():
    hasil = []
    for path in sorted(glob.glob(POLA_MASUKAN)):
        # Tahun diambil dari nama file, misalnya ..._2023.csv -> "2023"
        tahun = re.search(r"(\d{4})", os.path.basename(path)).group(1)
        data, dilewati = baca_tabel(path)
        sumber = (f"BPS Kabupaten Jember, Banyaknya Curah Hujan Menurut Kecamatan, Stasiun Pengukur, "
                  f"dan Bulan, {tahun} (jemberkab.bps.go.id; diakses 25-11-2026). Rata-rata stasiun per kecamatan.")

        for kecamatan, daftar_stasiun in data.items():
            for i, nama_bulan in enumerate(BULAN):
                # Rata-rata = jumlah nilai bulan ini dari semua stasiun / banyaknya stasiun
                total = sum(stasiun[i] for stasiun in daftar_stasiun)
                rata_rata = total / len(daftar_stasiun)
                hasil.append({
                    "tahun": tahun,
                    "wilayah": kecamatan,
                    "bulan": nama_bulan,
                    "curah_hujan_mm": round(rata_rata, 1),
                    "jumlah_stasiun": len(daftar_stasiun),
                    "status_data": "RESMI (BPS)",
                    "sumber": sumber,
                })

        jumlah_stasiun = sum(len(s) for s in data.values())
        print(f"{tahun}: {len(data)} kecamatan, {jumlah_stasiun} stasiun; dilewati: {dilewati}")

    with open(FILE_KELUARAN, "w", encoding="utf-8", newline="") as f:
        penulis = csv.DictWriter(f, fieldnames=list(hasil[0]))
        penulis.writeheader()
        penulis.writerows(hasil)
    print(f"{len(hasil)} baris -> {FILE_KELUARAN}")


if __name__ == "__main__":
    main()
