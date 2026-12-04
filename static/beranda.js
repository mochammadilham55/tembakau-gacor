// =====================================================================
// TembakauGacor - animasi halaman beranda
//   1. Navbar berubah gelap setelah digulir, menu HP bisa dibuka-tutup
//   2. Elemen .muncul tampil dengan animasi saat masuk layar
//   3. Angka ringkas dihitung naik
//   4. Menu navbar menandai bagian yang sedang dibaca
//   5. Efek parallax ringan pada gambar hero
// =====================================================================

const navbar = document.getElementById("navbar");
const tombolMenu = document.getElementById("tombolMenu");
const menu = document.getElementById("menu");
const latarHero = document.getElementById("heroLatar");
const hematGerak = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// ---------- 1. Navbar ----------
function aturNavbar() {
  navbar.classList.toggle("padat", window.scrollY > 40);
}

tombolMenu.addEventListener("click", function () {
  const buka = menu.classList.toggle("buka");
  tombolMenu.setAttribute("aria-expanded", buka);
});
// Menu HP ditutup lagi setelah salah satu tautan dipilih
menu.querySelectorAll("a").forEach(function (a) {
  a.addEventListener("click", function () {
    menu.classList.remove("buka");
    tombolMenu.setAttribute("aria-expanded", false);
  });
});

// ---------- 2. Animasi muncul saat digulir ----------
// Elemen bersebelahan dalam satu grid diberi jeda bertahap agar muncul bergantian.
document.querySelectorAll(".kartu-grid, .angka-grid, .langkah-grid, .teknik-grid").forEach(function (grid) {
  Array.from(grid.children).forEach(function (anak, i) {
    anak.style.setProperty("--tunda", (i * 0.12) + "s");
  });
});

const pengamat = new IntersectionObserver(function (daftar) {
  daftar.forEach(function (item) {
    if (item.isIntersecting) {
      item.target.classList.add("tampil");
      const angka = item.target.querySelector("[data-hitung]");
      if (angka) hitungNaik(angka);
      pengamat.unobserve(item.target);   // cukup sekali
    }
  });
}, { threshold: 0.15, rootMargin: "0px 0px -40px 0px" });

document.querySelectorAll(".muncul").forEach(function (el) {
  pengamat.observe(el);
});

// ---------- 3. Angka dihitung naik dari 0 ----------
function hitungNaik(el) {
  const target = Number(el.dataset.hitung);
  if (hematGerak) { el.textContent = target; return; }
  const lama = 1400;   // milidetik
  const mulai = performance.now();
  function langkah(sekarang) {
    const t = Math.min(1, (sekarang - mulai) / lama);
    const halus = 1 - Math.pow(1 - t, 3);   // melambat di akhir
    el.textContent = Math.round(target * halus);
    if (t < 1) requestAnimationFrame(langkah);
  }
  requestAnimationFrame(langkah);
}

// ---------- 4. Tandai menu bagian yang sedang dibaca ----------
const tautanMenu = {};
menu.querySelectorAll('a[href^="#"]').forEach(function (a) {
  tautanMenu[a.getAttribute("href").slice(1)] = a;
});
const pengamatBagian = new IntersectionObserver(function (daftar) {
  daftar.forEach(function (item) {
    const a = tautanMenu[item.target.id];
    if (a && item.isIntersecting) {
      Object.values(tautanMenu).forEach(function (x) { x.classList.remove("aktif"); });
      a.classList.add("aktif");
    }
  });
}, { rootMargin: "-45% 0px -50% 0px" });
document.querySelectorAll("#beranda, main section[id]").forEach(function (b) {
  pengamatBagian.observe(b);
});

// ---------- 5. Parallax: gambar hero bergerak lebih lambat dari halaman ----------
function aturParallax() {
  if (hematGerak) return;
  const y = window.scrollY;
  if (y < window.innerHeight) {
    latarHero.style.translate = "0 " + (y * 0.3) + "px";
  }
}

let menunggu = false;
window.addEventListener("scroll", function () {
  if (menunggu) return;
  menunggu = true;
  requestAnimationFrame(function () {
    aturNavbar();
    aturParallax();
    menunggu = false;
  });
}, { passive: true });
aturNavbar();
