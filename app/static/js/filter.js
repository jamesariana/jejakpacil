// 7. Filter yang langsung diterapkan.
//    Form dengan atribut data-autosubmit dikirim begitu pilihan (radio atau
//    dropdown, atau sakelar) diganti, jadi tidak perlu tombol "Terapkan". Kolom pencarian
//    tetap dikirim lewat tombol Cari atau Enter.
document.querySelectorAll("form[data-autosubmit]").forEach((form) => {
  form.addEventListener("change", (event) => {
    if (event.target.matches("select, input[type=radio], input[type=checkbox]")) {
      form.requestSubmit ? form.requestSubmit() : form.submit();
    }
  });
  // Kolom yang kosong tidak ikut dikirim, supaya alamat halaman tetap pendek
  // (misalnya /pengalaman?prodi=Sistem+Informasi, bukan ?q=&angkatan=&skill=...).
  form.addEventListener("submit", () => {
    form.querySelectorAll("input[name], select[name]").forEach((field) => {
      if (field.value === "" && field.type !== "checkbox") field.disabled = true;
    });
  });
});

// 13. Filter Jelajahi dilipat di HP.
//     Di layar sempit, panel filter panjang sekali sehingga hasil baru terlihat setelah
//     menggulir jauh. Di sana filter selain kolom pencarian disembunyikan di balik tombol
//     "Filter". Filter yang aktif tetap terlihat sebagai chip di bawah panel.
document.querySelectorAll("[data-filter-toggle]").forEach((button) => {
  const form = button.closest("form");
  const small = window.matchMedia("(max-width: 640px)");
  const setOpen = (open) => {
    form.classList.toggle("is-collapsed", !open);
    button.setAttribute("aria-expanded", String(open));
  };
  const update = () => {
    button.hidden = !small.matches;
    setOpen(!small.matches);
  };
  update();
  small.addEventListener("change", update);
  button.addEventListener("click", () => setOpen(button.getAttribute("aria-expanded") !== "true"));
});
