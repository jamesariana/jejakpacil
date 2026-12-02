"""Tes: Beranda dan tombol bahasa."""



from tests.base import BaseTest


class HomeTest(BaseTest):
    def test_beranda_tamu_menjelaskan_fitur(self):
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn("Yang bisa kamu lakukan di sini", page)
        self.assertIn("Cara kerjanya", page)

    def test_beranda_setelah_masuk_berisi_daftar_cek(self):
        self.register()
        self.login()
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn("Halo, Budi", page)
        self.assertIn("0 dari 5 selesai", page)

        self.add_experience()
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn("1 dari 5 selesai", page)

    def test_menu_utama_empat_bagian(self):
        page = self.client.get("/").get_data(as_text=True)
        nav = page.split('aria-label="Menu utama"')[1].split("</nav>")[0]
        self.assertEqual(nav.count("<a "), 4)
        self.assertIn("Jelajahi", nav)

    def test_chip_filter_mempertahankan_kata_kunci(self):
        page = self.client.get("/pengalaman?q=engineer").get_data(as_text=True)
        self.assertIn("/pengalaman?q=engineer&amp;jenis=magang", page)


class LanguageTest(BaseTest):
    """Tombol bahasa: Indonesia bawaan, Inggris lewat /bahasa/en, tetap setelah masuk."""

    def test_bahasa_bawaan_indonesia(self):
        page = self.client.get("/perusahaan").get_data(as_text=True)
        self.assertIn('lang="id"', page)
        self.assertIn("Cari nama perusahaan", page)

    def test_ganti_ke_inggris_lalu_kembali(self):
        response = self.client.get("/bahasa/en?next=/perusahaan")
        self.assertEqual(response.headers["Location"], "/perusahaan")
        page = self.client.get("/perusahaan").get_data(as_text=True)
        self.assertIn('lang="en"', page)
        self.assertIn("Search company name", page)
        self.client.get("/bahasa/id?next=/")
        self.assertIn("Cari nama perusahaan", self.client.get("/perusahaan").get_data(as_text=True))

    def test_next_luar_situs_ditolak(self):
        response = self.client.get("/bahasa/en?next=https://contoh.com")
        self.assertEqual(response.headers["Location"], "/")

    def test_bahasa_tetap_setelah_masuk(self):
        self.register()
        self.client.get("/bahasa/en?next=/")
        self.login()
        self.assertIn("Sign out", self.client.get("/").get_data(as_text=True))

    def test_semua_teks_halaman_utama_punya_terjemahan(self):
        from app import i18n

        self.register()
        self.client.get("/bahasa/en?next=/")
        self.login()
        i18n.MISSING.clear()
        for url in ("/", "/perusahaan", "/pengalaman", "/mahasiswa", "/forum/", "/statistik",
                    "/pengalaman/tambah", "/profil/edit", "/forum/buat"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(sorted(i18n.MISSING), [])
