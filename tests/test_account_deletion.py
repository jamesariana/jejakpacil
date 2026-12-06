"""Tes: Hapus akun sendiri (/akun/hapus)."""

import io
import os

from app import i18n
from tests.base import BaseTest, png_bytes


class AccountDeletionTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.register(email="budi@ui.ac.id", name="Budi Santoso")      # id 1, akan menghapus akun
        self.register(email="sari@ui.ac.id", name="Sari Wulandari")    # id 2
        self.register(email="tono@ui.ac.id", name="Tono Prasetyo")     # id 3
        self.category_id = self.db("SELECT id FROM categories LIMIT 1", one=True)["id"]

    def delete(self, password="rahasia123"):
        return self.client.post("/akun/hapus", data={"password": password})

    def uploaded(self, folder):
        path = os.path.join(self.app.config["UPLOAD_FOLDER"], folder)
        return sorted(os.listdir(path)) if os.path.isdir(path) else []

    def count(self, table, where="1 = 1", params=()):
        return self.db(f"SELECT COUNT(*) AS n FROM {table} WHERE {where}", params, one=True)["n"]

    def test_halaman_butuh_login(self):
        response = self.client.get("/akun/hapus")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/masuk", response.headers["Location"])

    def test_halaman_tampil_dan_ada_tautan_di_edit_profil(self):
        self.login()
        page = self.client.get("/akun/hapus").get_data(as_text=True)
        self.assertIn("Yang ikut terhapus", page)
        self.assertIn("data-confirm", page)
        self.assertIn("/akun/hapus", self.client.get("/profil/edit").get_data(as_text=True))

    def test_kata_sandi_salah_tidak_menghapus(self):
        self.login()
        response = self.delete("salah-total")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Kata sandi saat ini salah", response.get_data(as_text=True))
        self.assertEqual(self.count("users", "email = 'budi@ui.ac.id'"), 1)

    def test_kata_sandi_salah_berulang_dibatasi(self):
        self.login()
        for _ in range(5):
            self.delete("salah-total")
        response = self.delete()  # kata sandi benar, tetapi sudah terlalu banyak percobaan gagal
        self.assertIn("Terlalu banyak percobaan", response.get_data(as_text=True))
        self.assertEqual(self.count("users", "email = 'budi@ui.ac.id'"), 1)

    def test_hapus_akun_keluar_dan_tidak_bisa_masuk_lagi(self):
        self.login()
        response = self.delete()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.count("users", "email = 'budi@ui.ac.id'"), 0)
        self.assertEqual(self.client.get("/profil/edit").status_code, 302)  # sesi sudah berakhir
        self.assertIn("Email atau kata sandi salah", self.login().get_data(as_text=True))

    def test_email_yang_sama_bisa_mendaftar_lagi(self):
        self.login()
        self.delete()
        self.register(email="budi@ui.ac.id", name="Budi Baru")
        self.assertEqual(self.login().status_code, 302)
        self.assertEqual(self.db("SELECT full_name FROM users WHERE email = 'budi@ui.ac.id'", one=True)["full_name"], "Budi Baru")

    def test_data_ikut_terhapus_dan_milik_orang_lain_aman(self):
        # Budi: pengalaman, thread, balasan, suara, chat.
        self.login()
        self.add_experience()
        self.client.post("/forum/buat", data={
            "title": "Thread milik Budi", "body": "Isi thread Budi.", "category_id": str(self.category_id)})
        self.client.post("/forum/t/1/balas", data={"body": "Balasan Budi sendiri"})
        conversation = int(self.client.post("/pesan/mulai/2").headers["Location"].rsplit("/", 1)[1])
        self.client.post(f"/pesan/{conversation}/kirim", data={"body": "Halo Sari"})
        # Sari: thread sendiri, membalas thread Budi, memberi suara.
        self.logout()
        self.login(email="sari@ui.ac.id")
        self.client.post("/forum/buat", data={
            "title": "Thread milik Sari", "body": "Isi thread Sari.", "category_id": str(self.category_id)})
        self.client.post("/forum/t/1/balas", data={"body": "Balasan Sari di thread Budi"})
        self.client.post("/forum/t/2/balas", data={"body": "Sari menjawab dirinya sendiri"})
        self.client.post("/forum/t/1/suara")
        self.logout()

        self.login()
        self.delete()

        self.assertEqual(self.count("experiences"), 0)
        self.assertEqual(self.count("user_skills"), 0)
        self.assertEqual(self.count("conversations"), 0)
        self.assertEqual(self.count("messages"), 0)
        self.assertEqual(self.count("threads", "author_id = 1"), 0)
        self.assertEqual(self.count("replies", "author_id = 1"), 0)
        self.assertEqual(self.count("notifications", "user_id = 1"), 0)
        # Milik orang lain tidak tersentuh.
        self.assertEqual(self.count("users"), 2)
        self.assertEqual(self.count("threads", "author_id = 2"), 1)
        self.assertEqual(self.count("replies", "author_id = 2 AND thread_id = 2"), 1)
        # Balasan Sari di thread Budi ikut hilang bersama thread-nya; tidak ada baris yatim.
        self.assertEqual(self.count("replies", "thread_id = 1"), 0)
        self.assertEqual(self.db("PRAGMA foreign_key_check"), [])
        # Perusahaan yang ditambahkan Budi tetap ada, tanpa pembuatnya.
        company = self.db("SELECT created_by FROM companies", one=True)
        self.assertIsNotNone(company)
        self.assertIsNone(company["created_by"])

        # Halaman yang biasa dibuka orang lain tetap bisa dibuka, dan pencarian forum tidak rusak.
        self.login(email="sari@ui.ac.id")
        for url in ("/", "/forum/", "/forum/t/2", "/mahasiswa", "/perusahaan", "/pengalaman", "/notifikasi/",
                    "/pesan/", "/statistik"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertNotIn("Thread milik Budi", self.client.get("/forum/", query_string={"q": "Budi"}).get_data(as_text=True))
        self.assertIn("Thread milik Sari", self.client.get("/forum/", query_string={"q": "Sari"}).get_data(as_text=True))

    def test_file_unggahan_ikut_terhapus(self):
        self.login()
        # Foto profil, CV, dan bukti pengalaman.
        self.client.post("/profil/edit", data={
            "full_name": "Budi Santoso", "prodi": "Sistem Informasi", "angkatan": "2024", "status": "aktif",
            "photo": (io.BytesIO(png_bytes()), "foto.png"),
            "cv": (io.BytesIO(b"%PDF-1.4 contoh"), "cv.pdf"),
        }, content_type="multipart/form-data")
        self.add_experience(proof=(io.BytesIO(png_bytes()), "bukti.png"))
        # Lampiran forum (thread Budi) dan lampiran chat.
        self.client.post("/forum/buat", data={
            "title": "Thread berfoto", "body": "Ada fotonya.", "category_id": str(self.category_id),
            "files": [(io.BytesIO(png_bytes()), "a.png")]}, content_type="multipart/form-data")
        conversation = int(self.client.post("/pesan/mulai/2").headers["Location"].rsplit("/", 1)[1])
        self.client.post(f"/pesan/{conversation}/kirim", data={
            "body": "Ini fotonya", "files": [(io.BytesIO(png_bytes()), "b.png")]}, content_type="multipart/form-data")
        # Sari membalas thread Budi dengan foto: file ini harus ikut terhapus juga.
        self.logout()
        self.login(email="sari@ui.ac.id")
        self.client.post("/forum/t/1/balas", data={
            "body": "Balasan berfoto", "files": [(io.BytesIO(png_bytes()), "c.png")]}, content_type="multipart/form-data")
        # Sari juga punya foto di thread sendiri; ini harus tetap ada.
        self.client.post("/forum/buat", data={
            "title": "Thread Sari berfoto", "body": "Foto Sari.", "category_id": str(self.category_id),
            "files": [(io.BytesIO(png_bytes()), "d.png")]}, content_type="multipart/form-data")
        self.logout()

        for folder in ("photos", "cv", "proofs", "forum", "chat"):
            self.assertTrue(self.uploaded(folder), folder)
        self.assertEqual(len(self.uploaded("forum")), 3)
        sari_file = self.db("SELECT stored_name FROM attachments WHERE uploader_id = 2 AND thread_id = 2", one=True)["stored_name"]

        self.login()
        self.delete()

        for folder in ("photos", "cv", "proofs", "chat"):
            self.assertEqual(self.uploaded(folder), [], folder)
        self.assertEqual(self.uploaded("forum"), [sari_file])  # hanya file milik Sari yang tersisa
        self.assertEqual(self.count("attachments"), 1)

    def test_admin_terakhir_tidak_bisa_menghapus_diri(self):
        self.make_admin("budi@ui.ac.id")
        self.login()
        page = self.client.get("/akun/hapus").get_data(as_text=True)
        self.assertIn("satu-satunya admin", page)
        self.delete()
        self.assertEqual(self.count("users", "email = 'budi@ui.ac.id'"), 1)

    def test_admin_boleh_menghapus_diri_kalau_ada_admin_lain(self):
        self.make_admin("budi@ui.ac.id")
        self.make_admin("sari@ui.ac.id")
        self.login()
        self.delete()
        self.assertEqual(self.count("users", "email = 'budi@ui.ac.id'"), 0)
        self.assertEqual(self.count("users", "role = 'admin'"), 1)

    def test_orang_lain_tidak_bisa_menghapus_akun_lewat_alamat_ini(self):
        # Alamat ini hanya menghapus akun yang sedang masuk; tidak ada parameter id yang bisa dimanipulasi.
        self.login(email="sari@ui.ac.id")
        self.client.post("/akun/hapus", data={"password": "rahasia123", "user_id": "1"})
        self.assertEqual(self.count("users", "email = 'budi@ui.ac.id'"), 1)
        self.assertEqual(self.count("users", "email = 'sari@ui.ac.id'"), 0)

    def test_semua_teks_halaman_punya_terjemahan(self):
        self.login()
        self.client.get("/bahasa/en?next=/")
        i18n.MISSING.clear()
        self.client.get("/akun/hapus")
        self.client.get("/profil/edit")
        self.delete("salah-total")
        self.assertEqual(sorted(i18n.MISSING), [])
        response = self.client.post("/akun/hapus", data={"password": "rahasia123"}, follow_redirects=True)
        self.assertIn("have been deleted", response.get_data(as_text=True))  # pesan sukses, bahasa tetap Inggris
        self.assertEqual(sorted(i18n.MISSING), [])


class AccountDeletionCsrfTest(BaseTest):
    csrf_enabled = True

    def test_tanpa_token_csrf_ditolak(self):
        self.app.config["CSRF_ENABLED"] = False  # hanya untuk menyiapkan akun; daftar dan masuk tanpa token
        self.register()
        self.login()
        self.app.config["CSRF_ENABLED"] = True
        response = self.client.post("/akun/hapus", data={"password": "rahasia123"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM users", one=True)["n"], 1)