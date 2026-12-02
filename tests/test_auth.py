"""Tes: Daftar, masuk, CSRF, kata sandi, dan email."""

import os
import re
from unittest import mock

from app import create_app
from app.db import query
from tests.base import BaseTest


class AuthTest(BaseTest):
    def test_email_non_ui_ditolak(self):
        response = self.register(email="budi@gmail.com", verify=False)
        self.assertIn("@ui.ac.id", response.get_data(as_text=True))
        self.assertIsNone(self.db("SELECT 1 FROM users", one=True))

    def test_harus_verifikasi_sebelum_masuk(self):
        self.register(verify=False)
        response = self.login()
        self.assertIn("belum diverifikasi", response.get_data(as_text=True))

    def test_daftar_verifikasi_masuk(self):
        self.register()
        response = self.login()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/forum/").status_code, 200)

    def test_kata_sandi_disimpan_sebagai_hash(self):
        self.register()
        user = self.db("SELECT password_hash FROM users", one=True)
        self.assertNotIn("rahasia123", user["password_hash"])

    def test_kata_sandi_salah(self):
        self.register()
        response = self.login(password="salah-total")
        self.assertIn("Email atau kata sandi salah", response.get_data(as_text=True))

    def test_alumni_wajib_tahun_lulus(self):
        response = self.register(status="alumni", verify=False)
        self.assertIn("Isi tahun lulus", response.get_data(as_text=True))

    def test_token_palsu_ditolak(self):
        self.register(verify=False)
        self.client.get("/verifikasi/token-palsu")
        self.assertEqual(self.db("SELECT is_verified FROM users", one=True)["is_verified"], 0)

    def test_halaman_terbatas_butuh_login(self):
        for path in ("/forum/", "/mahasiswa", "/pengalaman/tambah", "/profil/edit"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 302, path)
            self.assertIn("/masuk", response.headers["Location"])

    def test_next_tidak_bisa_keluar_situs(self):
        self.register()
        response = self.client.post(
            "/masuk?next=https://situs-jahat.example",
            data={"email": "budi@ui.ac.id", "password": "rahasia123"},
        )
        self.assertEqual(response.headers["Location"], "/")


class CsrfTest(BaseTest):
    csrf_enabled = True

    def test_post_tanpa_token_ditolak(self):
        response = self.client.post("/masuk", data={"email": "a@ui.ac.id", "password": "x"})
        self.assertEqual(response.status_code, 400)

    def test_post_dengan_token_diterima(self):
        self.client.get("/masuk")  # membuat token di sesi
        with self.client.session_transaction() as session:
            token = session["_csrf"]
        response = self.client.post("/masuk", data={"email": "a@ui.ac.id", "password": "x", "csrf_token": token})
        self.assertEqual(response.status_code, 200)


class PasswordTest(BaseTest):
    """Lupa kata sandi, atur ulang, ganti kata sandi, dan pembatas percobaan masuk."""

    def setUp(self):
        super().setUp()
        self.register()

    def reset_link(self):
        """Ambil tautan atur ulang dari pesan flash (mode pengembangan)."""
        self.client.post("/lupa-kata-sandi", data={"email": "budi@ui.ac.id"})
        page = self.client.get("/masuk").get_data(as_text=True)
        match = re.search(r'<a href="(http://localhost/atur-ulang-kata-sandi/[^"]+)">', page)  # tautan, bukan teks
        self.assertIsNotNone(match)
        return match.group(1).replace("http://localhost", "")

    def test_lupa_kata_sandi_lalu_masuk_dengan_yang_baru(self):
        link = self.reset_link()
        response = self.client.post(link, data={"password": "sandiBaru2026", "password2": "sandiBaru2026"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.login(password="rahasia123").status_code, 200)  # sandi lama ditolak
        self.assertEqual(self.login(password="sandiBaru2026").status_code, 302)

    def test_tautan_atur_ulang_hanya_sekali_pakai(self):
        link = self.reset_link()
        self.client.post(link, data={"password": "sandiBaru2026", "password2": "sandiBaru2026"})
        response = self.client.get(link)
        self.assertIn("/lupa-kata-sandi", response.headers["Location"])

    def test_tautan_mode_pengembangan_bisa_diklik(self):
        # Pesan berisi tautan tidak boleh tampil sebagai teks HTML mentah (&lt;a href=...).
        page = self.client.get("/masuk").get_data(as_text=True)
        self.assertIn('<a href="http://localhost/verifikasi/', page)

    def test_tautan_palsu_ditolak(self):
        response = self.client.get("/atur-ulang-kata-sandi/token-palsu")
        self.assertIn("/lupa-kata-sandi", response.headers["Location"])

    def test_email_tidak_terdaftar_tetap_pesan_sama(self):
        response = self.client.post("/lupa-kata-sandi", data={"email": "tidakada@ui.ac.id"}, follow_redirects=True)
        self.assertIn("Jika email itu terdaftar", response.get_data(as_text=True))
        self.assertNotIn("atur-ulang-kata-sandi/", response.get_data(as_text=True))

    def test_kata_sandi_mudah_ditebak_ditolak(self):
        link = self.reset_link()
        for weak in ("12345678", "budi2026x", "pendek"):
            page = self.client.post(link, data={"password": weak, "password2": weak}).get_data(as_text=True)
            self.assertIn('class="error"', page, weak)

    def test_ganti_kata_sandi_mengeluarkan_perangkat_lain(self):
        self.login()
        other_device = self.app.test_client()
        other_device.post("/masuk", data={"email": "budi@ui.ac.id", "password": "rahasia123"})
        self.assertEqual(other_device.get("/profil/edit").status_code, 200)

        wrong = self.client.post("/akun/kata-sandi", data={
            "current": "salah", "password": "sandiBaru2026", "password2": "sandiBaru2026"})
        self.assertIn("Kata sandi saat ini salah", wrong.get_data(as_text=True))
        self.client.post("/akun/kata-sandi", data={
            "current": "rahasia123", "password": "sandiBaru2026", "password2": "sandiBaru2026"})

        self.assertEqual(self.client.get("/profil/edit").status_code, 200)   # perangkat ini tetap masuk
        self.assertEqual(other_device.get("/profil/edit").status_code, 302)  # perangkat lain keluar

    def test_terlalu_banyak_percobaan_gagal_dikunci(self):
        for _ in range(5):
            self.login(password="salah-terus")
        page = self.login(password="rahasia123").get_data(as_text=True)  # sandi benar pun ditolak sementara
        self.assertIn("Terlalu banyak percobaan", page)
        with self.app.app_context():
            from app.db import execute
            execute("UPDATE rate_limits SET created_at = datetime('now', '-20 minutes')")
        self.assertEqual(self.login(password="rahasia123").status_code, 302)  # setelah 15 menit boleh lagi

    def test_masuk_berhasil_menghapus_hitungan_gagal(self):
        for _ in range(4):
            self.login(password="salah")
        self.login()
        self.assertIsNone(self.db("SELECT 1 FROM rate_limits WHERE kind = 'login-gagal'", one=True))


class MailTest(BaseTest):
    """Pengiriman email dan pengaturan untuk website online."""

    def setUp(self):
        super().setUp()
        self.register(verify=False)

    def use_mail(self):
        self.app.config.update(MAIL_SERVER="smtp.contoh.test", MAIL_USERNAME="kirim@contoh.test",
                               MAIL_PASSWORD="sandi", SHOW_DEV_LINKS=False)

    def test_tautan_atur_ulang_tidak_tampil_di_website_online(self):
        self.app.config["SHOW_DEV_LINKS"] = False
        self.client.post("/lupa-kata-sandi", data={"email": "budi@ui.ac.id"})
        page = self.client.get("/masuk").get_data(as_text=True)
        self.assertNotIn("atur-ulang-kata-sandi/", page)
        self.assertIn("Jika email itu terdaftar", page)

    def test_email_atur_ulang_terkirim_lewat_smtp(self):
        self.use_mail()
        with mock.patch("smtplib.SMTP") as smtp:
            self.client.post("/lupa-kata-sandi", data={"email": "budi@ui.ac.id"})
        server = smtp.return_value.__enter__.return_value
        server.login.assert_called_once_with("kirim@contoh.test", "sandi")
        message = server.send_message.call_args[0][0]
        self.assertEqual(message["To"], "budi@ui.ac.id")
        self.assertIn("/atur-ulang-kata-sandi/", message.get_content())
        page = self.client.get("/masuk").get_data(as_text=True)
        self.assertNotIn("atur-ulang-kata-sandi/", page)  # tautan hanya lewat email

    def test_email_verifikasi_terkirim_saat_mendaftar(self):
        self.use_mail()
        with mock.patch("smtplib.SMTP") as smtp:
            self.register(email="sari@ui.ac.id", name="Sari Dewi", verify=False)
        message = smtp.return_value.__enter__.return_value.send_message.call_args[0][0]
        self.assertEqual(message["To"], "sari@ui.ac.id")
        self.assertIn("/verifikasi/", message.get_content())

    def test_server_email_gagal_tidak_membuat_error(self):
        self.use_mail()
        with mock.patch("smtplib.SMTP", side_effect=OSError("jaringan mati")):
            response = self.client.post("/daftar", data={
                "full_name": "Sari Dewi", "email": "sari@ui.ac.id", "password": "rahasia123",
                "password2": "rahasia123", "prodi": "Sistem Informasi", "angkatan": "2024", "status": "aktif",
            }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Email verifikasi belum bisa dikirim", response.get_data(as_text=True))

    def fresh_app(self, **config):
        base = {"TESTING": True, "SECRET_KEY": "kunci-tes", "DATABASE": os.path.join(self.tmp, "tes.sqlite3"),
                "UPLOAD_FOLDER": os.path.join(self.tmp, "uploads"), "CSRF_ENABLED": False,
                "LOGO_FETCH_ENABLED": False}
        base.update(config)
        return create_app(base)

    def test_halaman_error_500(self):
        app = self.fresh_app(PROPAGATE_EXCEPTIONS=False)

        @app.route("/coba-rusak")
        def rusak():
            raise RuntimeError("sengaja")

        response = app.test_client().get("/coba-rusak")
        page = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 500)
        self.assertIn("Ada yang salah di server", page)
        self.assertNotIn("sengaja", page)

    def test_ip_pengunjung_terbaca_di_belakang_proxy(self):
        """Tanpa ProxyFix, semua pengunjung PythonAnywhere terlihat ber-IP sama dan saling memblokir."""
        app = self.fresh_app(BEHIND_PROXY=True)
        app.test_client().post("/masuk", data={"email": "budi@ui.ac.id", "password": "salah"},
                               headers={"X-Forwarded-For": "203.0.113.7"})
        with app.app_context():
            keys = [row["key"] for row in query("SELECT key FROM rate_limits WHERE kind = 'login-gagal-ip'")]
        self.assertEqual(keys, ["203.0.113.7"])
