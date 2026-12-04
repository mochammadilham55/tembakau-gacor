# Dasar dan batas ilmiah model air

Data BPS adalah curah hujan bulanan, bukan kelembapan tanah atau evapotranspirasi aktual. FAO Crop Water Needs, tabel 8, memberi Kc tembakau awal 0,35; perkembangan 0,75; pertengahan 1,10; akhir 0,90. Pemetaan ke lima fase aplikasi adalah 0,35 (persemaian, ekstrapolasi visual), 0,35 (pindah tanam), 0,75 (vegetatif), 1,10 (pembungaan), 0,90 (pemasakan). Pemetaan fase belum dikalibrasi untuk Na-Oogst.

ET0 skenario = 4 mm/hari x 30 hari = 120 mm. Ini asumsi, bukan ET0 terukur Jember. ETc = Kc x ET0. Kebutuhan skenario masing-masing 42, 42, 90, 132, 108 mm per 30 hari. Seluruh hujan diasumsikan tersedia sebagai pendekatan kasar; irigasi, limpasan, simpanan tanah, distribusi hujan dan drainase tidak dihitung. Faktor air = clamp(hujan/ETc, 0, 1); stres kering visual = 1 - faktor air.

Stres basah visual = clamp((hujan - 180)/(450 - 180), 0, 1). Kedua ambang masih heuristik dan tidak boleh diartikan sebagai ambang genangan ilmiah. Vigor visual = 1 - max(stres kering, stres basah). Indeks, kategori, warna, kelayuan, umur, ukuran piksel dan jumlah daun masih parameter visual, bukan hasil kalibrasi. Ky FAO total musim 0,9 dicatat sebagai referensi, tidak digunakan untuk menghitung stres bulanan karena Ky menghubungkan defisit ET dengan hasil panen, bukan stres fisiologis. Penelitian Jember 2021 mendukung hubungan hujan dan produksi, tidak memberikan koefisien stres tanaman.

## Referensi
- FAO Crop Water Needs, tabel 8: https://www.fao.org/4/s2022e/s2022e07.htm
- FAO Irrigation Scheduling, tabel 12: https://www.fao.org/4/x5647e/x5647e0e.htm
- Setyoningrum dkk. (2021): https://doi.org/10.25047/agropross.2021.203
- Kandidat referensi morfologi lokal: https://garuda.kemdiktisaintek.go.id/documents/detail/4975076
- Kandidat respons kekeringan: https://doi.org/10.1007/s10725-025-01318-2
- Musim tanam Na-Oogst (akhir kemarau, panen musim hujan): Muktianto & Diartho (2018), Caraka Tani 33(2):116, https://doi.org/10.20961/carakatani.v33i2.20598; Harlianingtyas dkk. (2021), Jurnal Ilmiah Inovasi 21(2):88, https://doi.org/10.25047/jii.v21i2.2615
- Umur bibit 40-55 hari setelah semai, panen 65/75/90 HST (varietas Rudau, bukan Besuki): Fefriyanti & Candra (2024), Complex 1(2):63-65, https://doi.org/10.66341/complex.v1i2.41
- Genangan menurunkan tinggi tanaman (kualitatif, tanpa ambang mm): Nurhidayati dkk. (2017), Bioscience Research 14(3):575, 580

Belum ada jurnal terverifikasi untuk ET0 4 mm/hari, ambang 180/450 mm/bulan, dan hujan efektif; ketiganya tetap asumsi model.

Validasi berikutnya memerlukan ET0 lokal, hujan efektif, data tanah dan pengamatan tanaman independen. Referensi kandidat morfologi dan kekeringan belum digunakan sebagai dasar angka.
