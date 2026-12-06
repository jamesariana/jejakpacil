"""Tes: Beranda dan tombol bahasa."""



from app.db import execute, query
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


class LookAndFeelTest(BaseTest):
    """Bagian tampilan yang ditambahkan setelah uji coba di HP dan laptop."""

    def setUp(self):
        super().setUp()
        self.register()
        self.login()

    def test_lencana_terbuka_untuk_ditanya(self):
        self.logout()
        self.register(email="sari@ui.ac.id", name="Sari Dewi")
        self.login()
        with self.app.app_context():
            execute("UPDATE users SET open_to_questions = 1, open_note = 'review CV' WHERE email = 'sari@ui.ac.id'")
        sari = self.db("SELECT id FROM users WHERE email = 'sari@ui.ac.id'", one=True)["id"]
        page = self.client.get(f"/mahasiswa/{sari}").get_data(as_text=True)
        self.assertIn("Terbuka untuk ditanya", page)
        self.assertIn("review CV", page)
        people = self.client.get("/mahasiswa?terbuka=1").get_data(as_text=True)
        self.assertIn("Sari Dewi", people)
        self.assertNotIn("Budi Santoso", people)

    def test_pengaturan_terbuka_di_edit_profil(self):
        page = self.client.get("/profil/edit").get_data(as_text=True)
        self.assertIn('name="open_to_questions"', page)
        self.assertIn('name="open_note"', page)

    def test_tombol_cerita_seleksi_mengisi_nama_perusahaan(self):
        page = self.client.get("/pengalaman/tambah?perusahaan=Tokopedia").get_data(as_text=True)
        self.assertIn('value="Tokopedia"', page)

    def test_tren_per_tahun_di_statistik(self):
        self.add_experience(start_date="2024-06", end_date="2024-08")
        self.add_experience(start_date="2025-06", end_date="2025-08", position="Data Analyst Intern")
        page = self.client.get("/statistik").get_data(as_text=True)
        self.assertIn("Pengalaman per tahun mulai", page)
        self.assertIn("2024", page)
        self.assertIn("2025", page)

    def test_filter_jelajahi_punya_tombol_lipat(self):
        page = self.client.get("/pengalaman").get_data(as_text=True)
        self.assertIn("data-filter-toggle", page)
        self.assertIn('id="filter-lain"', page)



class MetaTagTest(BaseTest):
    """Deskripsi dan Open Graph untuk mesin pencari dan kartu pratinjau tautan."""

    def test_beranda_punya_deskripsi_dan_gambar_pratinjau(self):
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn('<meta name="description" content="Riwayat magang dan kerja', page)
        self.assertIn('property="og:image" content="http://localhost/static/og-image.png"', page)
        self.assertEqual(self.client.get("/static/og-image.png").status_code, 200)

    def test_halaman_perusahaan_punya_deskripsi_sendiri(self):
        self.register()
        self.login()
        self.add_experience()
        self.make_admin("budi@ui.ac.id")
        company = self.db("SELECT id, slug FROM companies", one=True)
        with self.app.app_context():
            execute("UPDATE companies SET is_approved = 1 WHERE id = ?", (company["id"],))
        page = self.client.get(f"/perusahaan/{company['slug']}").get_data(as_text=True)
        self.assertIn('property="og:title" content="Tokopedia"', page)
        self.assertIn("1 mahasiswa dan alumni Fasilkom UI pernah magang atau bekerja di Tokopedia", page)


class InteractionTest(BaseTest):
    """Pop-up konfirmasi, pembesar foto, dan perayaan profil lengkap."""

    def setUp(self):
        super().setUp()
        self.register()
        self.login()

    def test_kerangka_popup_dan_pembesar_foto_ada(self):
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn('id="popup-konfirmasi"', page)
        self.assertIn('id="pembesar-foto"', page)

    def test_perayaan_hanya_saat_profil_baru_lengkap(self):
        # Empat dari lima sudah terisi; pengalaman pertama melengkapinya.
        with self.app.app_context():
            from app.queries import set_user_skills
            execute("UPDATE users SET bio = 'Halo', photo = 'foto.jpg', cv = 'cv.pdf' WHERE email = 'budi@ui.ac.id'")
            user_id = query("SELECT id FROM users WHERE email = 'budi@ui.ac.id'", one=True)["id"]
            set_user_skills(user_id, ["Python"])
        page = self.add_experience(follow_redirects=True).get_data(as_text=True)
        self.assertIn("Profilmu sudah lengkap!", page)
        self.assertIn("flash-celebrate", page)
        # Pengalaman kedua: profil sudah lengkap sebelumnya, jadi tidak dirayakan lagi.
        page = self.add_experience(position="Data Analyst Intern", follow_redirects=True).get_data(as_text=True)
        self.assertNotIn("Profilmu sudah lengkap!", page)
