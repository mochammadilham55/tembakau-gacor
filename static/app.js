// =====================================================================
// TembakauGacor - kode JavaScript halaman web
//
// Tugas file ini:
// 1. Mengambil daftar fase dan data curah hujan dari server (Flask).
// 2. Saat pengguna mengubah fase atau curah hujan, meminta gambar baru
//    (/render.png) dan informasi kondisi tanaman (/api/info).
// 3. Menampilkan hasilnya di halaman.
// =====================================================================

// Fungsi singkat untuk mengambil elemen HTML berdasarkan id.
// Contoh: $("hujan") sama dengan document.getElementById("hujan")
function $(id) {
  return document.getElementById(id);
}

// Batas slider curah hujan pada mode manual (mm/bulan).
// Pada mode data BPS, batas slider mengikuti nilai data (bisa lebih dari 500).
const MAKS_MANUAL = 500;

// ----- Keadaan (state) aplikasi -----
let fase = 0;            // fase yang sedang dipilih (0 sampai 4)
let daftarFase = [];     // daftar fase dari /api/fase
let dataBulan = [];      // data curah hujan dari /api/data
let timerPutar = null;   // timer tombol "Putar semua fase"
let timerTunda = null;   // timer agar slider tidak merender setiap milidetik
let nomorPermintaan = 0; // untuk mengabaikan jawaban server yang sudah kedaluwarsa
let gambarDepan = "A";   // gambar yang sedang terlihat: "A" atau "B"


// =====================================================================
// Bagian 1: memperbarui gambar dan informasi
// =====================================================================

// Menyusun parameter URL, misalnya "fase=2&hujan=120"
function buatQuery() {
  return "fase=" + fase + "&hujan=" + $("hujan").value;
}

// Ada dua <img> bertumpuk. Gambar baru dimuat di <img> belakang,
// lalu ditukar dengan efek memudar agar pergantian terlihat halus.
function tampilkanGambar(url, nomor) {
  const idBelakang = gambarDepan === "A" ? "gambarB" : "gambarA";
  const idDepan = gambarDepan === "A" ? "gambarA" : "gambarB";
  const belakang = $(idBelakang);
  const depan = $(idDepan);

  belakang.onload = function () {
    if (nomor !== nomorPermintaan) return; // sudah ada permintaan yang lebih baru
    belakang.style.opacity = 1;
    depan.style.opacity = 0;
    gambarDepan = gambarDepan === "A" ? "B" : "A";
    $("status").textContent = "";
    $("unduh").href = url;
  };
  belakang.onerror = function () {
    if (nomor === nomorPermintaan) $("status").textContent = "Gagal merender gambar.";
  };
  belakang.src = url;
}

// Menampilkan kondisi tanaman yang diterima dari /api/info
function tampilkanInfo(hasil) {
  const kondisi = hasil.kondisi;
  $("badge").textContent = "Fase " + (kondisi.fase + 1) + ": " + kondisi.nama + " (" + kondisi.hari + ")";
  $("o_indeks").textContent = kondisi.indeks_kondisi + "/100";
  $("o_daun").textContent = kondisi.jumlah_daun;
  $("o_mutu").textContent = kondisi.kategori_simulasi;
  $("o_ciri").textContent = kondisi.ciri;

  // Catatan ditampilkan sebagai daftar <li>
  $("o_catatan").innerHTML = "";
  for (const kalimat of kondisi.catatan) {
    const li = document.createElement("li");
    li.textContent = kalimat;
    $("o_catatan").appendChild(li);
  }

  $("o_node").textContent = "Jumlah node: " + hasil.jumlah_node;
  $("o_tree").textContent = tulisPohon(hasil.scene_graph, 0);
}

// Dipanggil jika /api/info gagal
function tampilkanGagal() {
  for (const id of ["o_indeks", "o_daun", "o_mutu", "o_ciri", "o_node", "o_tree"]) {
    $(id).textContent = "-";
  }
  $("o_catatan").textContent = "Informasi simulasi gagal dimuat.";
}

// Fungsi utama: dipanggil setiap kali fase atau curah hujan berubah
function perbarui() {
  $("v_hujan").textContent = $("hujan").value;
  const query = buatQuery();
  nomorPermintaan = nomorPermintaan + 1;
  const nomor = nomorPermintaan;

  // 1. Minta gambar baru. "t=" + waktu agar browser tidak memakai gambar lama dari cache.
  $("status").textContent = "Merender...";
  tampilkanGambar("/render.png?" + query + "&t=" + Date.now(), nomor);

  // 2. Tandai tombol fase yang aktif
  const tombolFase = document.querySelectorAll(".chip");
  tombolFase.forEach(function (tombol, i) {
    tombol.classList.toggle("on", i === fase);
  });

  // 3. Minta informasi kondisi tanaman
  fetch("/api/info?" + query)
    .then(function (jawaban) {
      if (!jawaban.ok) throw Error("API gagal");
      return jawaban.json();
    })
    .then(function (hasil) {
      if (nomor === nomorPermintaan) tampilkanInfo(hasil);
    })
    .catch(function () {
      if (nomor === nomorPermintaan) tampilkanGagal();
    });

  // 4. Tombol sebelumnya/berikutnya dimatikan di fase pertama/terakhir
  $("prev").disabled = fase <= 0;
  $("next").disabled = fase >= daftarFase.length - 1;
}

// Mengubah struktur scene graph menjadi teks bertingkat, contoh:
// Lahan
//   Langit
//   Tanaman
//     Ruas
function tulisPohon(node, tingkat) {
  let teks = "  ".repeat(tingkat) + node.nama;
  if (node.kali > 1) teks += " x" + node.kali;
  teks += "\n";
  for (const anak of node.anak || []) {
    teks += tulisPohon(anak, tingkat + 1);
  }
  return teks;
}


// =====================================================================
// Bagian 2: memilih fase dan memutar semua fase
// =====================================================================

function pilihFase(nomor) {
  // Batasi agar tetap di antara fase pertama dan terakhir
  fase = Math.max(0, Math.min(daftarFase.length - 1, nomor));
  perbarui();
}

function hentikanPutar() {
  if (timerPutar) {
    clearInterval(timerPutar);
    timerPutar = null;
    $("play").innerHTML = "&#9654; Putar semua fase";
  }
}

$("prev").onclick = function () {
  hentikanPutar();
  pilihFase(fase - 1);
};

$("next").onclick = function () {
  hentikanPutar();
  pilihFase(fase + 1);
};

$("play").onclick = function () {
  if (timerPutar) {          // sedang berputar: tombol berfungsi sebagai "Jeda"
    hentikanPutar();
    return;
  }
  if (fase >= daftarFase.length - 1) pilihFase(0);   // mulai lagi dari fase 1
  $("play").innerHTML = "&#9208; Jeda";
  // Pindah ke fase berikutnya setiap 2,2 detik
  timerPutar = setInterval(function () {
    if (fase >= daftarFase.length - 1) {
      hentikanPutar();
      return;
    }
    pilihFase(fase + 1);
  }, 2200);
};


// =====================================================================
// Bagian 3: data curah hujan BPS dan mode manual
// =====================================================================

// Mengisi <select> dengan pilihan baru, tanpa menghapus pilihan "- manual -"
function isiPilihan(id, daftarNilai) {
  const select = $(id);
  const nilaiLama = select.value;
  for (const opsi of select.querySelectorAll("option:not([value=''])")) {
    opsi.remove();
  }
  for (const nilai of daftarNilai) {
    const opsi = document.createElement("option");
    opsi.value = nilai;
    opsi.textContent = nilai;
    select.appendChild(opsi);
  }
  if (daftarNilai.includes(nilaiLama)) select.value = nilaiLama;   // pertahankan pilihan lama
}

// Menghapus nilai yang sama, contoh: [1, 1, 2] -> [1, 2]
function unik(daftar) {
  return [...new Set(daftar)];
}

// Kembali ke batas mode manual (0-500 mm).
// Mengembalikan true jika nilai slider ikut diturunkan.
function aturModeManual() {
  const slider = $("hujan");
  if (Number(slider.max) === MAKS_MANUAL) return false;   // sudah mode manual
  const perluTurun = Number(slider.value) > MAKS_MANUAL;
  slider.max = MAKS_MANUAL;
  if (perluTurun) slider.value = MAKS_MANUAL;
  return perluTurun;
}

// Mengisi keterangan sumber data di jendela "Tentang model"
function aturSumber(baris) {
  if (baris) {
    $("o_sumber").textContent = baris.sumber;
  } else {
    $("o_sumber").textContent = "Mode manual: curah hujan diatur dengan slider.";
  }
  $("ketdata").title = $("ketdata").textContent;   // teks lengkap saat kursor diarahkan
}

// Dipanggil saat tahun, kecamatan, atau bulan berubah
function terapkanData() {
  const tahun = $("tahun").value;
  const kecamatan = $("kecamatan").value;
  const bulan = $("bulan").value;
  const baris = dataBulan.find(function (r) {
    return r.tahun === tahun && r.wilayah === kecamatan && r.bulan === bulan;
  });

  // Bulan belum dipilih: pakai mode manual
  if (!baris) {
    const nilaiTurun = aturModeManual();
    $("ketdata").textContent = "Pilih bulan untuk memakai data BPS, atau atur slider secara manual (0-" + MAKS_MANUAL + " mm).";
    aturSumber(null);
    if (nilaiTurun) perbarui();
    return;
  }

  // Periksa apakah angka dari data masuk akal
  const nilai = Number(baris.curah_hujan_mm);
  const tidakValid = baris.curah_hujan_mm.trim() === "" || !Number.isFinite(nilai) || nilai < 0 || nilai > 5000;
  if (tidakValid) {
    $("ketdata").textContent = "Data tidak valid atau di luar batas teknis.";
    return;
  }

  // Lebarkan batas slider jika data lebih dari 500 mm, lalu pasang nilainya
  $("hujan").max = Math.max(MAKS_MANUAL, Math.ceil(nilai));
  $("hujan").value = nilai;
  $("ketdata").textContent = baris.bulan + " " + baris.tahun + ", Kec. " + baris.wilayah + ": " +
    baris.curah_hujan_mm + " mm (rata-rata " + baris.jumlah_stasiun + " stasiun, " + baris.status_data + ")";
  aturSumber(baris);
  perbarui();
}

$("tahun").addEventListener("change", function () {
  // Daftar kecamatan disesuaikan dengan tahun yang dipilih
  const barisTahunIni = dataBulan.filter(r => r.tahun === $("tahun").value);
  isiPilihan("kecamatan", unik(barisTahunIni.map(r => r.wilayah)));
  terapkanData();
});
$("kecamatan").addEventListener("change", terapkanData);
$("bulan").addEventListener("change", terapkanData);

// Slider digeser: otomatis masuk mode manual
$("hujan").addEventListener("input", function () {
  $("bulan").value = "";
  aturModeManual();
  $("ketdata").textContent = "Mode manual (0-" + MAKS_MANUAL + " mm).";
  aturSumber(null);

  // Tunggu 120 ms setelah slider berhenti, baru minta gambar baru
  clearTimeout(timerTunda);
  timerTunda = setTimeout(perbarui, 120);
});

// Tombol pembuka jendela (dialog)
$("bukaScene").onclick = () => $("dlgScene").showModal();
$("bukaModel").onclick = () => $("dlgModel").showModal();


// =====================================================================
// Bagian 4: persiapan saat halaman pertama kali dibuka
// =====================================================================

async function mulai() {
  // Ambil daftar fase dan data curah hujan secara bersamaan
  const [fases, data] = await Promise.all([
    fetch("/api/fase").then(r => r.json()),
    fetch("/api/data").then(r => r.json()),
  ]);
  daftarFase = fases;
  dataBulan = data;

  // Buat satu tombol untuk setiap fase.
  // Label dipendekkan, misalnya "Pembungaan dan pemangkasan" -> "Pembungaan".
  fases.forEach(function (f, i) {
    const tombol = document.createElement("button");
    tombol.className = "chip";
    tombol.title = f.nama;
    tombol.innerHTML = "<b>" + f.no + "</b><br>" + f.nama.replace(/ dan .*/, "");
    tombol.onclick = function () {
      hentikanPutar();
      pilihFase(i);
    };
    $("chips").appendChild(tombol);
  });

  // Isi pilihan tahun (terbaru dulu), kecamatan, dan bulan
  const daftarTahun = unik(data.map(r => r.tahun)).sort().reverse();
  isiPilihan("tahun", daftarTahun);
  isiPilihan("kecamatan", unik(data.filter(r => r.tahun === daftarTahun[0]).map(r => r.wilayah)));
  isiPilihan("bulan", unik(data.map(r => r.bulan)));

  terapkanData();
  perbarui();
}

mulai().catch(function () {
  $("status").textContent = "Data awal gagal dimuat. Muat ulang halaman.";
});
