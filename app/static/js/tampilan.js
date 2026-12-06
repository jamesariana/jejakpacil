// 16. Tampilan dan animasi: pesan pop-up (toast), pembesar foto, angka statistik yang
//     menghitung naik, kartu yang muncul saat digulir, dan perayaan profil lengkap.
//     Semuanya hanya hiasan: tanpa file ini situs tetap berfungsi seperti biasa.
//     Pengguna yang memilih "kurangi gerakan" di HP/laptopnya tidak mendapat animasi.
const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// ---------- a. Pesan pop-up (toast) ----------
// Pesan dari server (flash) dipindah ke pojok layar. Pesan berhasil hilang sendiri
// setelah 5 detik; pesan error tetap di tempatnya di atas halaman supaya tidak terlewat,
// dan pesan yang berisi tautan (misalnya tautan verifikasi) tidak pernah hilang sendiri.
const flashBox = document.querySelector(".flashes");
if (flashBox) {
  const closeLabel = document.body.dataset.closeLabel || "Tutup";
  const toastBox = document.createElement("div");
  toastBox.className = "toasts";
  toastBox.setAttribute("role", "status");
  toastBox.setAttribute("aria-live", "polite");

  const dismiss = (toast) => {
    toast.classList.add("is-leaving");
    setTimeout(() => toast.remove(), calm ? 0 : 250);
  };

  flashBox.querySelectorAll(".flash").forEach((flash) => {
    if (flash.classList.contains("flash-error")) return; // error tetap di halaman
    const toast = flash;
    toast.classList.add("toast");
    const close = document.createElement("button");
    close.type = "button";
    close.className = "toast-close";
    close.setAttribute("aria-label", closeLabel);
    close.textContent = "×";
    close.addEventListener("click", () => dismiss(toast));
    toast.append(close);
    toastBox.append(toast);
    if (!toast.querySelector("a")) {
      let timer = setTimeout(() => dismiss(toast), 5000);
      // Berhenti menghitung selama kursor di atas pesan, supaya sempat dibaca.
      toast.addEventListener("mouseenter", () => clearTimeout(timer));
      toast.addEventListener("mouseleave", () => { timer = setTimeout(() => dismiss(toast), 2500); });
    }
    if (toast.classList.contains("flash-celebrate")) celebrate();
  });
  if (toastBox.children.length) document.body.append(toastBox);
  if (!flashBox.children.length) flashBox.remove();
}

// ---------- b. Pembesar foto lampiran (forum dan chat) ----------
// Klik foto di kotak lampiran: foto tampil besar di tengah layar. Panah kiri/kanan
// (tombol atau keyboard) berpindah ke foto lain di kotak yang sama, Esc menutup.
const lightbox = document.getElementById("pembesar-foto");
if (lightbox && typeof lightbox.showModal === "function") {
  const img = lightbox.querySelector("[data-lightbox-img]");
  const caption = lightbox.querySelector("[data-lightbox-caption]");
  const link = lightbox.querySelector("[data-lightbox-link]");
  const prev = lightbox.querySelector("[data-lightbox-prev]");
  const next = lightbox.querySelector("[data-lightbox-next]");
  let photos = [];
  let index = 0;

  const show = (i) => {
    index = (i + photos.length) % photos.length;
    const photo = photos[index];
    const thumb = photo.querySelector("img");
    img.src = photo.href;
    img.alt = thumb ? thumb.alt : "";
    link.href = photo.href;
    caption.textContent = photos.length > 1 ? `${index + 1} / ${photos.length}` : "";
    prev.hidden = next.hidden = photos.length < 2;
  };

  document.addEventListener("click", (event) => {
    const photo = event.target.closest(".att-grid a");
    if (!photo || event.ctrlKey || event.metaKey || event.shiftKey) return; // Ctrl+klik tetap buka tab baru
    event.preventDefault();
    photos = Array.from(photo.closest(".att-grid").querySelectorAll("a"));
    show(photos.indexOf(photo));
    lightbox.showModal();
  });
  prev.addEventListener("click", () => show(index - 1));
  next.addEventListener("click", () => show(index + 1));
  lightbox.querySelector("[data-lightbox-close]").addEventListener("click", () => lightbox.close());
  lightbox.addEventListener("click", (event) => {
    if (event.target === lightbox || event.target.tagName === "FIGURE") lightbox.close();
  });
  lightbox.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") show(index - 1);
    if (event.key === "ArrowRight") show(index + 1);
  });
  lightbox.addEventListener("close", () => { img.removeAttribute("src"); });
}

// ---------- c. Angka statistik menghitung naik dari 0 ----------
if (!calm) {
  document.querySelectorAll(".stat-tile dd, .stat-row dd").forEach((el) => {
    const target = Number(el.textContent.trim());
    if (!Number.isInteger(target) || target <= 1) return;
    const start = performance.now();
    const duration = 700;
    el.textContent = "0";
    const step = (now) => {
      const t = Math.min(1, (now - start) / duration);
      el.textContent = String(Math.round(target * (1 - Math.pow(1 - t, 3)))); // melambat di akhir
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
}

// ---------- d. Kartu muncul halus saat digulir ke dalam layar ----------
// Hanya kartu yang awalnya di bawah layar yang dianimasikan, supaya isi yang sudah
// terlihat saat halaman dibuka tidak berkedip.
if (!calm && "IntersectionObserver" in window) {
  const cards = document.querySelectorAll(".exp-card, .company-row, .people > li, .chart, .aside-card, .thread-card");
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("is-visible");
      observer.unobserve(entry.target);
    });
  }, { rootMargin: "0px 0px -40px 0px" });
  cards.forEach((card) => {
    if (card.getBoundingClientRect().top < window.innerHeight) return;
    card.classList.add("reveal");
    observer.observe(card);
  });
}

// ---------- e. Perayaan saat profil lengkap 5 dari 5 ----------
// Dipanggil oleh pesan dengan kategori "celebrate" (lihat profile_just_completed di queries.py).
function celebrate() {
  if (calm) return;
  const colors = ["#3f6a9e", "#769fcd", "#b9d7ea", "#f05454", "#f2c14e", "#2f9e5b"];
  const layer = document.createElement("div");
  layer.className = "confetti";
  layer.setAttribute("aria-hidden", "true");
  for (let i = 0; i < 70; i++) {
    const piece = document.createElement("span");
    piece.style.left = `${Math.random() * 100}%`;
    piece.style.background = colors[i % colors.length];
    piece.style.animationDelay = `${Math.random() * 0.6}s`;
    piece.style.animationDuration = `${2.2 + Math.random() * 1.6}s`;
    piece.style.setProperty("--drift", `${(Math.random() - 0.5) * 240}px`);
    piece.style.setProperty("--spin", `${(Math.random() - 0.5) * 1440}deg`);
    layer.append(piece);
  }
  document.body.append(layer);
  setTimeout(() => layer.remove(), 4500);
}
