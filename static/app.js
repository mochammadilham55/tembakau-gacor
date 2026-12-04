// =====================================================================
// TembakauGacor - kode JavaScript halaman web
//
// Tugas file ini:
// 1. Mengambil daftar fase dan data curah hujan dari server (Flask).
// 2. Saat pengguna mengubah umur/fase tanaman atau curah hujan, meminta
//    gambar baru (/render.png) dan informasi kondisi tanaman (/api/info).
// 3. Menampilkan hasilnya di halaman, termasuk animasi tumbuh.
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
let umur = 40;           // umur tanaman dalam hari sejak benih disebar
let fase = 0;            // fase sesuai umur (0 sampai 4)
let daftarFase = [];     // daftar fase dari /api/fase (nama, umur, kebutuhan air)
let dataBulan = [];      // data curah hujan dari /api/data
let putarAktif = false;  // true selama tombol "Putar" berjalan
let timerTunda = null;   // timer agar slider hujan tidak merender setiap milidetik
let nomorPermintaan = 0; // untuk mengabaikan jawaban server yang sudah kedaluwarsa
let gambarDepan = "A";   // gambar yang sedang terlihat: "A" atau "B"
let faseTampil = -1;     // fase yang gambarnya sedang terlihat (-1 = belum ada)
let umurTampil = -1;     // umur yang gambarnya sedang terlihat
let sibuk = false;       // sedang menunggu gambar dari slider umur
let antri = false;       // slider umur digeser lagi selama masih sibuk

// Animasi dimatikan jika pengguna memilih "kurangi gerakan" di perangkatnya
const hematGerak = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const JUMLAH_BINGKAI = 10;   // banyak gambar dalam satu animasi tumbuh
const JEDA_BINGKAI = 90;     // milidetik per gambar (10 x 90 ms = kira-kira 1 detik)
const LANGKAH_PUTAR = 3;     // tombol Putar menambah umur 3 hari setiap gambar


// =====================================================================
// Bagian 1: umur tanaman dan fase
// =====================================================================

// Umur tanaman paling tua (akhir fase terakhir)
function umurMaks() {
  return daftarFase[daftarFase.length - 1].umur[1];
}

// Mencari fase dari umur. Contoh: umur 70 ada di fase vegetatif (55-85 hari).
// Aturannya sama dengan fase_dari_umur() di graphics/growth.py.
function faseDariUmur(u) {
  for (let i = 0; i < daftarFase.length; i++) {
    if (u <= daftarFase[i].umur[1]) return i;
  }
  return daftarFase.length - 1;
}

// Teks umur: sebelum pindah tanam dihitung sejak sebar, sesudahnya dalam HST
function teksUmur(u) {
  const hariPindah = daftarFase[0].umur[1];
  if (u <= hariPindah) return "hari ke-" + Math.round(u) + " sejak sebar";
  return Math.round(u - hariPindah) + " hari setelah tanam";
}

// Menampilkan umur pada slider dan label
function tampilkanUmur(u) {
  $("umur").value = u;
  $("v_umur").textContent = "hari ke-" + Math.round(u);
  const hariPindah = daftarFase[0].umur[1];
  $("v_hst").textContent = u <= hariPindah ? "(sejak benih disebar)" : "(" + teksUmur(u) + ")";
}


// =====================================================================
// Bagian 2: slider curah hujan berwarna (zona kering, cukup, basah)
// =====================================================================

function aturZonaHujan() {
  const slider = $("hujan");
  const maks = Number(slider.max);
  const hujan = Number(slider.value);
  const butuh = daftarFase.length ? daftarFase[fase].kebutuhan_air : 0;   // ETc fase ini
  const ambang = Number(slider.dataset.ambang);   // mulai terlalu basah
  const batas = Number(slider.dataset.batas);     // basah penuh

  // Posisi suatu nilai di slider, dari 0 (kiri) sampai 1 (kanan)
  function posisi(nilai) {
    return Math.min(1, nilai / maks);
  }
  function persen(nilai) {
    return (posisi(nilai) * 100).toFixed(1) + "%";
  }

  // 1. Warna jalur: coklat (kurang air) -> hijau (cukup) -> biru (berlebih).
  //    Batasnya mengikuti rumus model: stres kering hilang di ETc, stres basah mulai di ambang.
  slider.style.setProperty("--zona", "linear-gradient(to right, #b5793a 0%, #7cb855 " + persen(butuh) +
    ", #7cb855 " + persen(ambang) + ", #3d7fd0 " + persen(batas) + ", #2a5ba3 100%)");

  // 2. Angka penanda di bawah slider. Titik tengah tombol geser bergerak dari 8px sampai lebar-8px.
  const tanda = $("tanda");
  tanda.innerHTML = "";
  const lebar = tanda.clientWidth || 300;
  const daftarTanda = [[butuh, "ETc " + Math.round(butuh)], [ambang, String(ambang)], [batas, String(batas)]];
  daftarTanda.forEach(function ([nilai, teks], i) {
    // Jika ETc terlalu dekat dengan angka ambang, tulisan ETc disembunyikan agar tidak bertumpuk
    if (i === 0 && (posisi(ambang) - posisi(nilai)) * lebar < 36) teks = "";
    const span = document.createElement("span");
    span.style.left = "calc(8px + " + posisi(nilai).toFixed(4) + " * (100% - 16px))";
    span.textContent = teks;
    tanda.appendChild(span);
  });

  // 3. Label zona di samping angka hujan
  let nama = "Cukup air";
  let kelas = "cukup";
  if (hujan < butuh) {
    nama = "Kurang air";
    kelas = "kering";
  } else if (hujan > ambang) {
    nama = "Terlalu basah";
    kelas = "basah";
  }
  $("zona").textContent = nama;
  $("zona").className = "zona " + kelas;
  $("zona").title = "Kebutuhan air fase ini " + Math.round(butuh) + " mm/bulan; di atas " + ambang + " mm mulai terlalu basah";
}


// =====================================================================
// Bagian 3: menampilkan gambar
// =====================================================================

// Menyusun parameter URL, misalnya "umur=70&hujan=120"
function buatQuery(u) {
  return "umur=" + u + "&hujan=" + $("hujan").value;
}

// Menunggu beberapa milidetik, dipakai di dalam fungsi async: await tunggu(90)
function tunggu(ms) {
  return new Promise(function (selesai) {
    setTimeout(selesai, ms);
  });
}

// Mengambil gambar dari server sebagai "blob" (isi file di memori) dan
// mengembalikan alamat sementara yang bisa dipasang di <img>.
function ambilGambar(url) {
  return fetch(url)
    .then(function (jawaban) {
      if (!jawaban.ok) throw Error("render gagal");
      return jawaban.blob();
    })
    .then(function (berkas) {
      return URL.createObjectURL(berkas);
    });
}

// Memasang alamat sementara di <img>, lalu menghapus alamat lama dari memori
function pasangGambar(img, alamat) {
  const lama = img.dataset.blob;
  img.src = alamat;
  img.dataset.blob = alamat;
  if (lama) URL.revokeObjectURL(lama);
}

// Cara 1 - memudar: gambar baru dimuat di <img> belakang, lalu ditukar dengan efek memudar.
// Dipakai saat hujan diubah atau fase turun.
function tampilkanPudar(url, nomor) {
  return new Promise(function (selesai) {
    const belakang = $(gambarDepan === "A" ? "gambarB" : "gambarA");
    const depan = $(gambarDepan === "A" ? "gambarA" : "gambarB");
    belakang.onload = function () {
      if (nomor === nomorPermintaan) {   // abaikan jika sudah ada permintaan yang lebih baru
        belakang.style.opacity = 1;
        depan.style.opacity = 0;
        gambarDepan = gambarDepan === "A" ? "B" : "A";
        $("status").textContent = "";
      }
      selesai();
    };
    belakang.onerror = function () {
      if (nomor === nomorPermintaan) $("status").textContent = "Gagal merender gambar.";
      selesai();
    };
    const lama = belakang.dataset.blob;
    delete belakang.dataset.blob;
    belakang.src = url;
    if (lama) URL.revokeObjectURL(lama);
  });
}

// Cara 2 - langsung: gambar yang terlihat langsung diganti tanpa memudar.
// Dipakai saat slider umur digeser dan saat tombol Putar berjalan, agar terasa cepat.
async function tampilkanLangsung(url, nomor) {
  try {
    const alamat = await ambilGambar(url);
    if (nomor !== nomorPermintaan) {
      URL.revokeObjectURL(alamat);
      return;
    }
    pasangGambar($(gambarDepan === "A" ? "gambarA" : "gambarB"), alamat);
    $("status").textContent = "";
  } catch (galat) {
    if (nomor === nomorPermintaan) $("status").textContent = "Gagal merender gambar.";
  }
}

// Cara 3 - animasi tumbuh saat fase naik.
// Umur dinaikkan dari awal sampai akhir fase dalam beberapa langkah. Server menggambar
// setiap langkah (bentuk di antara fase lama dan fase baru), lalu diputar berurutan.
// umurLama: umur yang terlihat sebelumnya. Jika masih di fase yang sama, animasi mulai dari situ.
async function animasiTumbuh(nomor, umurLama) {
  let [mulai, akhir] = daftarFase[fase].umur;
  if (umurLama > mulai && umurLama < akhir) mulai = umurLama;
  const depan = $(gambarDepan === "A" ? "gambarA" : "gambarB");

  // 1. Minta semua bingkai sekaligus agar server merender bersamaan
  const daftarUmur = [];
  const permintaan = [];
  for (let k = 1; k <= JUMLAH_BINGKAI; k++) {
    const t = k / JUMLAH_BINGKAI;
    const halus = 1 - (1 - t) * (1 - t);   // cepat di awal, melambat di akhir
    const u = Math.round((mulai + (akhir - mulai) * halus) * 10) / 10;
    daftarUmur.push(u);
    permintaan.push(ambilGambar("/render.png?" + buatQuery(u)));
  }

  // 2. Tampilkan bingkai satu per satu. Slider umur ikut bergerak.
  for (let k = 0; k < permintaan.length; k++) {
    let alamat;
    try {
      [alamat] = await Promise.all([permintaan[k], tunggu(JEDA_BINGKAI)]);
    } catch (galat) {
      if (nomor === nomorPermintaan) await tampilkanPudar("/render.png?" + buatQuery(umur), nomor);
      return;
    }
    if (nomor !== nomorPermintaan) {   // pengguna sudah memilih yang lain: hentikan animasi
      URL.revokeObjectURL(alamat);
      permintaan.slice(k + 1).forEach(function (p) {
        p.then(URL.revokeObjectURL).catch(function () {});
      });
      return;
    }
    pasangGambar(depan, alamat);
    tampilkanUmur(daftarUmur[k]);
  }
  $("status").textContent = "";
}

// Menampilkan kondisi tanaman yang diterima dari /api/info
function tampilkanInfo(hasil) {
  const kondisi = hasil.kondisi;
  $("badge").textContent = "Fase " + (kondisi.fase + 1) + ": " + kondisi.nama + " · " + teksUmur(umur);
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

// Fungsi utama: dipanggil setiap kali umur, fase, atau curah hujan berubah.
// cara = "pudar" (bawaan), "langsung", atau "tumbuh". Hasilnya Promise yang selesai
// setelah gambar tampil, sehingga tombol Putar bisa menunggu.
function perbarui(cara) {
  $("v_hujan").textContent = $("hujan").value;
  fase = faseDariUmur(umur);
  aturZonaHujan();
  nomorPermintaan = nomorPermintaan + 1;
  const nomor = nomorPermintaan;
  const query = buatQuery(umur);

  // 1. Minta gambar baru dengan cara yang dipilih
  $("status").textContent = "Merender...";
  const umurLama = umurTampil;
  umurTampil = umur;
  let selesai;
  if (cara === "tumbuh" && !hematGerak) {
    selesai = animasiTumbuh(nomor, umurLama);
  } else {
    tampilkanUmur(umur);
    // "t=" + waktu agar browser tidak memakai gambar lama dari cache
    const url = "/render.png?" + query + "&t=" + Date.now();
    selesai = cara === "langsung" ? tampilkanLangsung(url, nomor) : tampilkanPudar(url, nomor);
  }
  faseTampil = fase;
  $("unduh").href = "/render.png?" + query;

  // 2. Tandai tombol fase yang aktif; tombol panah dimatikan di fase pertama/terakhir
  document.querySelectorAll(".chip").forEach(function (tombol, i) {
    tombol.classList.toggle("on", i === fase);
  });
  $("prev").disabled = fase <= 0;
  $("next").disabled = fase >= daftarFase.length - 1;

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

  return selesai;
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
// Bagian 4: memilih fase, menggeser umur, dan memutar pertumbuhan
// =====================================================================

// Memilih fase: umur dipindah ke akhir fase itu (tanaman tumbuh penuh pada fase tersebut).
// Jika fase naik, tanaman ditampilkan dengan animasi tumbuh.
function pilihFase(nomor) {
  nomor = Math.max(0, Math.min(daftarFase.length - 1, nomor));
  umur = daftarFase[nomor].umur[1];
  const naik = nomor > faseTampil || (nomor === faseTampil && umur > umurTampil);
  perbarui(naik ? "tumbuh" : "pudar");
}

// Slider umur: gambar diminta lagi hanya setelah gambar sebelumnya selesai,
// agar server tidak kebanjiran permintaan saat slider digeser cepat.
async function perbaruiUmur() {
  if (sibuk) {
    antri = true;
    return;
  }
  sibuk = true;
  do {
    antri = false;
    await perbarui("langsung");
  } while (antri);
  sibuk = false;
}

$("umur").addEventListener("input", function () {
  hentikanPutar();
  umur = Number($("umur").value);
  $("v_umur").textContent = "hari ke-" + umur;
  perbaruiUmur();
});

function hentikanPutar() {
  putarAktif = false;
  $("play").innerHTML = "&#9654; Putar pertumbuhan";
}

// Tombol Putar: umur dinaikkan sedikit demi sedikit sampai panen,
// sehingga tanaman terlihat tumbuh terus dari bibit.
async function putar() {
  putarAktif = true;
  $("play").innerHTML = "&#9208; Jeda";
  if (umur >= umurMaks()) umur = 0;   // sudah di akhir: mulai lagi dari benih
  while (putarAktif && umur < umurMaks()) {
    umur = Math.min(umurMaks(), umur + LANGKAH_PUTAR);
    await Promise.all([perbarui("langsung"), tunggu(60)]);
  }
  hentikanPutar();
}

$("prev").onclick = function () {
  hentikanPutar();
  pilihFase(fase - 1);
};

$("next").onclick = function () {
  hentikanPutar();
  // Jika tanaman belum tumbuh penuh di fase ini, tombol -> menumbuhkan sampai akhir fase ini dulu
  pilihFase(umur < daftarFase[fase].umur[1] ? fase : fase + 1);
};

$("play").onclick = function () {
  if (putarAktif) {          // sedang berputar: tombol berfungsi sebagai "Jeda"
    hentikanPutar();
  } else {
    putar();
  }
};


// =====================================================================
// Bagian 5: data curah hujan BPS dan mode manual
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
    aturZonaHujan();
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
  aturZonaHujan();   // warna zona langsung diperbarui tanpa menunggu gambar
  $("v_hujan").textContent = $("hujan").value;

  // Tunggu 120 ms setelah slider berhenti, baru minta gambar baru
  clearTimeout(timerTunda);
  timerTunda = setTimeout(perbarui, 120);
});

// Tombol pembuka jendela (dialog)
$("bukaScene").onclick = () => $("dlgScene").showModal();
$("bukaModel").onclick = () => $("dlgModel").showModal();


// =====================================================================
// Bagian 6: persiapan saat halaman pertama kali dibuka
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
  $("umur").max = umurMaks();
  pilihFase(0);   // tanaman tumbuh dari kecambah sampai akhir persemaian
}

mulai().catch(function () {
  $("status").textContent = "Data awal gagal dimuat. Muat ulang halaman.";
});
