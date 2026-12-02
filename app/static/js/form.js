// JavaScript kecil untuk kenyamanan form. Situs tetap berfungsi tanpa file ini,
// karena semua validasi yang sebenarnya dilakukan di server (Python).

// 1. Tampilkan isian hanya saat pilihan tertentu dipilih.
//    Contoh: isian "Tahun lulus" hanya muncul jika Status = alumni.
//    Bisa dipasang di <select> atau di pembungkus sekelompok radio (fieldset).
document.querySelectorAll("[data-toggle-target]").forEach((control) => {
  const target = document.getElementById(control.dataset.toggleTarget);
  if (!target) return;
  const currentValue = () => {
    if (control.tagName === "SELECT") return control.value;
    const checked = control.querySelector("input:checked");
    return checked ? checked.value : "";
  };
  const update = () => {
    target.hidden = currentValue() !== control.dataset.toggleValue;
  };
  control.addEventListener("change", update);
  update();
});

// 2. Kotak centang yang mematikan isian lain.
//    Contoh: "Masih berjalan" mematikan isian "Bulan selesai".
document.querySelectorAll("[data-disables]").forEach((checkbox) => {
  const target = document.getElementById(checkbox.dataset.disables);
  if (!target) return;
  const update = () => {
    target.disabled = checkbox.checked;
  };
  checkbox.addEventListener("change", update);
  update();
});

// 3. Minta konfirmasi sebelum tindakan yang tidak bisa dibatalkan (hapus, gabung, blokir).
//    Dipasang di document (fase capture) supaya juga berlaku untuk form yang baru
//    muncul belakangan, misalnya tombol Hapus di pesan chat yang baru masuk.
//    Pertanyaannya ditampilkan di pop-up #popup-konfirmasi (base.html). Kiriman pertama
//    selalu ditahan; kalau pengguna memilih "ya", form dikirim ulang dengan tanda
//    data-confirmed sehingga lolos pemeriksaan ini.
const confirmPopup = document.getElementById("popup-konfirmasi");

function askConfirm(message, submitter) {
  if (!confirmPopup || typeof confirmPopup.showModal !== "function") {
    return Promise.resolve(window.confirm(message)); // browser lama: kotak bawaan
  }
  const okButton = confirmPopup.querySelector("[data-confirm-ok]");
  confirmPopup.querySelector("[data-confirm-text]").textContent = message;
  // Tombol "ya" memakai teks tombol aslinya ("Hapus", "Blokir", ...) supaya jelas apa yang terjadi.
  const label = submitter && submitter.textContent.trim();
  okButton.textContent = label && label.length <= 30 ? label : okButton.dataset.defaultLabel;
  confirmPopup.returnValue = "";
  confirmPopup.showModal();
  return new Promise((resolve) => {
    confirmPopup.addEventListener("close", () => resolve(confirmPopup.returnValue === "ya"), { once: true });
  });
}

if (confirmPopup) {
  // Klik di latar gelap di luar kotak = batal.
  confirmPopup.addEventListener("click", (event) => {
    if (event.target === confirmPopup) confirmPopup.close("batal");
  });
}

document.addEventListener("submit", (event) => {
  const form = event.target.closest("form[data-confirm]");
  if (!form) return;
  if (form.dataset.confirmed) {
    delete form.dataset.confirmed;
    return;
  }
  event.preventDefault();
  event.stopImmediatePropagation();
  const submitter = event.submitter && event.submitter.form === form ? event.submitter : null;
  askConfirm(form.dataset.confirm, submitter).then((ok) => {
    if (!ok) return;
    form.dataset.confirmed = "1";
    if (form.requestSubmit) form.requestSubmit(submitter || undefined);
    else form.submit();
  });
}, true);

// 4. Tutup menu akun saat pengguna mengklik di luar menu.
document.addEventListener("click", (event) => {
  document.querySelectorAll("details.menu[open]").forEach((menu) => {
    if (!menu.contains(event.target)) menu.removeAttribute("open");
  });
});

// 15. Cegah form terkirim dua kali karena tombol diklik berulang saat internet lambat.
//     Tombol tidak dimatikan (disabled), karena tombol yang dimatikan tidak ikut terkirim
//     padahal beberapa tombol membawa nilai, misalnya name="action" value="sembunyikan"
//     di panel admin. Sebagai gantinya, kiriman kedua dari form yang sama dibatalkan.
//     Form yang dikirim lewat JavaScript (chat) sudah memanggil preventDefault, jadi dilewati.
document.addEventListener("submit", (event) => {
  const form = event.target;
  if (event.defaultPrevented || (form.method || "").toLowerCase() !== "post") return;
  if (form.dataset.submitting) {
    event.preventDefault();
    return;
  }
  form.dataset.submitting = "1";
  form.setAttribute("aria-busy", "true");
  // Tombol yang diklik diberi tanda sibuk (lihat .is-submitting di 15-penyempurnaan.css).
  if (event.submitter) event.submitter.classList.add("is-submitting");
  // Pengaman: kalau server tidak membalas dengan halaman baru (misalnya unduhan file),
  // form dibuka lagi setelah 10 detik supaya tetap bisa dipakai.
  setTimeout(() => unlockForm(form), 10000);
});

function unlockForm(form) {
  delete form.dataset.submitting;
  form.removeAttribute("aria-busy");
  form.querySelectorAll(".is-submitting").forEach((button) => button.classList.remove("is-submitting"));
}

// Saat pengguna menekan Kembali, browser bisa menampilkan halaman lama dari cache
// lengkap dengan form yang masih terkunci. Buka lagi semuanya.
window.addEventListener("pageshow", (event) => {
  if (event.persisted) document.querySelectorAll("form[data-submitting]").forEach(unlockForm);
});
