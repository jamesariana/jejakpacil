"""Tes: Direktori perusahaan, panel admin, dan pengambilan logo."""

import io
import os
from unittest import mock

from app.db import execute
from app.logos import fetch_logo
from tests.base import BaseTest, png_bytes


class CompanyAndAdminTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.register()
        self.login()
        self.add_experience()
        self.add_experience(company_name="PT Tokopedia", position="QA Intern")
        self.logout()
        self.register(email="admin@ui.ac.id", name="Admin Tes")
        self.make_admin("admin@ui.ac.id")

    def test_perusahaan_muncul_setelah_disetujui(self):
        self.assertNotIn("Tokopedia", self.client.get("/perusahaan").get_data(as_text=True))
        self.assertEqual(self.client.get("/perusahaan/tokopedia").status_code, 404)
        self.login(email="admin@ui.ac.id")
        self.client.post("/admin/perusahaan/1/setujui")
        self.logout()
        page = self.client.get("/perusahaan").get_data(as_text=True)
        self.assertIn("Tokopedia", page)
        self.assertIn("1 magang", page)

    def test_panel_admin_tertutup_untuk_anggota(self):
        self.login()
        self.assertEqual(self.client.get("/admin/").status_code, 403)
        self.assertEqual(self.client.post("/admin/perusahaan/1/setujui").status_code, 403)

    def test_filter_dan_urutan_perusahaan(self):
        self.login(email="admin@ui.ac.id")
        self.client.post("/admin/perusahaan/1/setujui")
        self.logout()
        semua = self.client.get("/perusahaan").get_data(as_text=True)
        self.assertIn("Tokopedia", semua)
        self.assertIn("dir-chip-n", semua)  # jumlah per industri tampil
        for urut in ("populer", "terbaru", "az", "ngawur"):
            self.assertEqual(self.client.get(f"/perusahaan?urut={urut}").status_code, 200)
        lain = self.client.get("/perusahaan?industri=Kesehatan").get_data(as_text=True)
        self.assertNotIn("Tokopedia", lain)
        self.assertIn("Hapus filter", lain)

    def test_filter_jelajahi(self):
        self.login(email="admin@ui.ac.id")
        self.client.post("/admin/perusahaan/1/setujui")
        semua = self.client.get("/pengalaman").get_data(as_text=True)
        self.assertIn("Software Engineer Intern", semua)
        self.assertNotIn("dir-active", semua)  # belum ada filter aktif
        hasil = self.client.get("/pengalaman?jenis=fulltime&terverifikasi=1").get_data(as_text=True)
        self.assertNotIn("Software Engineer Intern", hasil)
        self.assertIn("Hapus filter Terverifikasi", hasil)  # label filter bisa dihapus satu per satu

    def test_gabung_perusahaan(self):
        self.login(email="admin@ui.ac.id")
        self.client.post("/admin/perusahaan/gabung", data={"source_id": "2", "target_id": "1"})
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM companies", one=True)["n"], 1)
        self.assertEqual(
            self.db("SELECT COUNT(*) AS n FROM experiences WHERE company_id = 1", one=True)["n"], 2
        )

    def test_verifikasi_pengalaman(self):
        with self.app.app_context():
            execute("UPDATE experiences SET verification = 'menunggu' WHERE id = 1")
        self.login(email="admin@ui.ac.id")
        self.client.post("/admin/pengalaman/1/putuskan", data={"decision": "terverifikasi"})
        self.assertEqual(
            self.db("SELECT verification FROM experiences WHERE id = 1", one=True)["verification"],
            "terverifikasi",
        )

    def test_unggah_logo(self):
        self.login(email="admin@ui.ac.id")
        self.client.post(
            "/admin/perusahaan/1/edit",
            data={
                "name": "Tokopedia", "domain": "tokopedia.com", "industry": "E-commerce",
                "is_approved": "1", "logo": (io.BytesIO(png_bytes()), "logo.png"),
            },
            content_type="multipart/form-data",
        )
        company = self.db("SELECT * FROM companies WHERE id = 1", one=True)
        self.assertTrue(company["logo"].endswith(".png"))
        with self.client.get(f"/media/logos/{company['logo']}") as response:
            self.assertEqual(response.status_code, 200)
        self.assertIn(company["logo"], self.client.get("/perusahaan").get_data(as_text=True))

    def test_ekspor_csv(self):
        self.login(email="admin@ui.ac.id")
        response = self.client.get("/admin/ekspor.csv")
        self.assertEqual(response.mimetype, "text/csv")
        self.assertIn("Budi Santoso", response.get_data(as_text=True))


class LogoFetchTest(BaseTest):
    """Pengambilan logo diuji dengan balasan tiruan, tanpa benar-benar memakai internet."""

    def setUp(self):
        super().setUp()
        self.app.config["LOGO_FETCH_ENABLED"] = True

    def test_logo_tersimpan(self):
        fake = mock.Mock(status_code=200, content=png_bytes())
        with self.app.app_context(), mock.patch("app.logos.requests.get", return_value=fake) as get:
            filename = fetch_logo("tokopedia.com")
            self.assertIn("tokopedia.com", get.call_args.args[0])
            path = os.path.join(self.app.config["UPLOAD_FOLDER"], "logos", filename)
            self.assertTrue(os.path.exists(path))

    def test_pindah_ke_penyedia_berikutnya(self):
        responses = [mock.Mock(status_code=404, content=b""), mock.Mock(status_code=200, content=png_bytes())]
        with self.app.app_context(), mock.patch("app.logos.requests.get", side_effect=responses) as get:
            self.assertIsNotNone(fetch_logo("tokopedia.com"))
            self.assertEqual(get.call_count, 2)

    def test_balasan_bukan_gambar(self):
        fake = mock.Mock(status_code=200, content=b"<html>bukan gambar</html>")
        with self.app.app_context(), mock.patch("app.logos.requests.get", return_value=fake):
            self.assertIsNone(fetch_logo("tokopedia.com"))

    def test_tanpa_internet(self):
        import requests

        with self.app.app_context(), mock.patch(
            "app.logos.requests.get", side_effect=requests.ConnectionError
        ):
            self.assertIsNone(fetch_logo("tokopedia.com"))
