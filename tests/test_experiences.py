"""Tes: Riwayat pengalaman, aturan privasi, dan cerita seleksi."""

import io

from app.db import execute
from tests.base import BaseTest, png_bytes


class ExperienceTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.register()
        self.login()

    def test_tambah_pengalaman_membuat_perusahaan_menunggu(self):
        self.add_experience()
        company = self.db("SELECT * FROM companies", one=True)
        self.assertEqual(company["name"], "Tokopedia")
        self.assertEqual(company["domain"], "tokopedia.com")
        self.assertEqual(company["is_approved"], 0)
        # Skill ganda (Python, python) hanya tersimpan sekali.
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM experience_skills", one=True)["n"], 2)

    def test_nama_perusahaan_tidak_dobel(self):
        self.add_experience()
        self.add_experience(company_name="tokopedia", position="Data Analyst Intern")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM companies", one=True)["n"], 1)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM experiences", one=True)["n"], 2)

    def test_tanggal_selesai_sebelum_mulai_ditolak(self):
        response = self.add_experience(start_date="2025-08", end_date="2025-06")
        self.assertIn("tidak boleh sebelum", response.get_data(as_text=True))
        self.assertIsNone(self.db("SELECT 1 FROM experiences", one=True))

    def test_masih_berjalan(self):
        self.add_experience(is_current="1", end_date="")
        self.assertIsNone(self.db("SELECT end_date FROM experiences", one=True)["end_date"])

    def test_visibilitas(self):
        self.add_experience(position="Posisi Publik", visibility="publik")
        self.add_experience(position="Posisi Sivitas", visibility="sivitas")
        self.add_experience(position="Posisi Privat", visibility="privat")
        with self.app.app_context():
            execute("UPDATE companies SET is_approved = 1")

        # Pemilik melihat semuanya di profilnya.
        own = self.client.get("/mahasiswa/1").get_data(as_text=True)
        for text in ("Posisi Publik", "Posisi Sivitas", "Posisi Privat"):
            self.assertIn(text, own)

        # Pengguna lain yang masuk: publik dan sivitas saja.
        self.logout()
        self.register(email="sari@ui.ac.id", name="Sari Dewi")
        self.login(email="sari@ui.ac.id")
        other = self.client.get("/mahasiswa/1").get_data(as_text=True)
        self.assertIn("Posisi Sivitas", other)
        self.assertNotIn("Posisi Privat", other)

        # Pengunjung tanpa akun: publik saja.
        self.logout()
        guest = self.client.get("/pengalaman").get_data(as_text=True)
        self.assertIn("Posisi Publik", guest)
        self.assertNotIn("Posisi Sivitas", guest)
        self.assertNotIn("Posisi Privat", guest)

    def test_tidak_bisa_mengubah_milik_orang_lain(self):
        self.add_experience()
        self.logout()
        self.register(email="sari@ui.ac.id", name="Sari Dewi")
        self.login(email="sari@ui.ac.id")
        self.assertEqual(self.client.get("/pengalaman/1/edit").status_code, 403)
        self.assertEqual(self.client.post("/pengalaman/1/hapus").status_code, 403)
        self.assertIsNotNone(self.db("SELECT 1 FROM experiences WHERE id = 1", one=True))

    def test_bukti_hanya_untuk_pemilik_dan_admin(self):
        self.add_experience(proof=(io.BytesIO(png_bytes()), "bukti.png"))
        experience = self.db("SELECT proof, verification FROM experiences", one=True)
        self.assertEqual(experience["verification"], "menunggu")
        url = f"/media/proofs/{experience['proof']}"
        with self.client.get(url) as response:
            self.assertEqual(response.status_code, 200)

        self.logout()
        self.assertEqual(self.client.get(url).status_code, 403)
        self.register(email="sari@ui.ac.id", name="Sari Dewi")
        self.login(email="sari@ui.ac.id")
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_file_bukan_gambar_ditolak(self):
        response = self.add_experience(proof=(io.BytesIO(b"<script>alert(1)</script>"), "jahat.png"))
        self.assertIn("Bukti harus berupa PDF atau gambar", response.get_data(as_text=True))
        self.assertIsNone(self.db("SELECT 1 FROM experiences", one=True))

    def test_mengubah_fakta_membatalkan_verifikasi(self):
        self.add_experience()
        with self.app.app_context():
            execute("UPDATE experiences SET verification = 'terverifikasi'")
        data = {
            "company_name": "Tokopedia", "position": "Posisi Lain", "type": "magang",
            "start_date": "2025-06", "end_date": "2025-08", "work_mode": "hybrid",
            "how_obtained": "portal", "visibility": "publik", "role_category": "swe_backend",
        }
        self.client.post("/pengalaman/1/edit", data=data, content_type="multipart/form-data")
        self.assertEqual(self.db("SELECT verification FROM experiences", one=True)["verification"], "belum")


class SelectionStoryTest(BaseTest):
    """Bidang pekerjaan (ROLE_CATEGORIES) dan cerita seleksi."""

    def setUp(self):
        super().setUp()
        self.register()
        self.login()

    def approve_companies(self):
        with self.app.app_context():
            execute("UPDATE companies SET is_approved = 1")

    def test_bidang_wajib_diisi(self):
        page = self.add_experience(role_category="").get_data(as_text=True)
        self.assertIn("Pilih bidang pekerjaan", page)
        self.assertIsNone(self.db("SELECT 1 FROM experiences", one=True))

    def test_cerita_seleksi_tersimpan_dan_tampil(self):
        self.add_experience(
            selection_stages=["wawancara_hr", "berkas", "bukan-tahap"],  # urutan dirapikan, yang tidak dikenal dibuang
            selection_weeks="5", selection_difficulty="4",
            selection_questions="Rancang sistem pemendek URL.", selection_tips="Latihan LeetCode sebulan.",
        )
        row = self.db("SELECT * FROM experiences", one=True)
        self.assertEqual(row["selection_stages"], "berkas,wawancara_hr")
        self.assertEqual((row["selection_weeks"], row["selection_difficulty"]), (5, 4))
        self.approve_companies()
        page = self.client.get("/perusahaan/tokopedia").get_data(as_text=True)
        self.assertIn("Proses seleksi di Tokopedia", page)
        self.assertIn("Dirangkum dari 1 cerita seleksi", page)
        self.assertIn("Latihan LeetCode sebulan.", page)
        self.assertIn("Seleksi CV / berkas", page)

    def test_lama_proses_tidak_masuk_akal_ditolak(self):
        page = self.add_experience(selection_weeks="99").get_data(as_text=True)
        self.assertIn("antara 1 dan 52 minggu", page)

    def test_cerita_seleksi_privat_tidak_bocor(self):
        self.add_experience(visibility="privat", selection_tips="Rahasia sekali")
        self.approve_companies()
        self.logout()
        page = self.client.get("/perusahaan/tokopedia").get_data(as_text=True)
        self.assertNotIn("Rahasia sekali", page)
        self.assertIn("Belum ada yang menceritakan proses seleksinya", page)

    def test_filter_bidang_dan_cerita_di_jelajahi(self):
        self.add_experience(position="Data Analyst Intern", role_category="data_analyst", selection_weeks="3")
        self.add_experience(position="Backend Intern", role_category="swe_backend")
        self.approve_companies()
        page = self.client.get("/pengalaman?bidang=data_analyst").get_data(as_text=True)
        self.assertIn("Data Analyst Intern", page)
        self.assertNotIn("Backend Intern", page)
        page = self.client.get("/pengalaman?cerita=1").get_data(as_text=True)
        self.assertIn("Data Analyst Intern", page)
        self.assertNotIn("Backend Intern", page)

    def test_statistik_bidang_dan_tahapan(self):
        self.add_experience(selection_stages=["berkas", "tes_online"])
        page = self.client.get("/statistik").get_data(as_text=True)
        self.assertIn("Bidang yang paling banyak diambil", page)
        self.assertIn("Tahapan seleksi yang paling sering dilalui", page)

    def test_form_edit_mengingat_tahapan(self):
        self.add_experience(selection_stages=["berkas", "psikotes"])
        page = self.client.get("/pengalaman/1/edit").get_data(as_text=True)
        self.assertRegex(page, r'value="psikotes" checked')
        self.assertNotRegex(page, r'value="tes_online" checked')
