"""Tes: Simpanan / bookmark (/tersimpan)."""

from tests.base import BaseTest


class BookmarkTest(BaseTest):
    def setUp(self):
        super().setUp()
        # Sari punya thread dan pengalaman; Budi yang menyimpan.
        self.register(email="sari@ui.ac.id", name="Sari Wulandari")
        self.login(email="sari@ui.ac.id")
        category_id = self.db("SELECT id FROM categories WHERE slug = 'magang'", one=True)["id"]
        self.client.post("/forum/buat", data={
            "title": "Tips lolos wawancara Tokopedia", "body": "Latihan studi kasus dulu.", "category_id": str(category_id),
        })
        self.add_experience(position="Data Analyst Intern", visibility="sivitas")
        self.logout()
        self.register()  # Budi
        self.login()
        self.sari = self.db("SELECT id FROM users WHERE email = 'sari@ui.ac.id'", one=True)["id"]
        self.thread = self.db("SELECT id FROM threads", one=True)["id"]
        self.exp = self.db("SELECT id FROM experiences", one=True)["id"]

    def save(self, kind, target_id, fetch=False):
        headers = {"X-Requested-With": "fetch"} if fetch else {}
        return self.client.post(f"/tersimpan/{kind}/{target_id}", data={"next": "/forum/"}, headers=headers)

    def n_bookmarks(self):
        return self.db("SELECT COUNT(*) AS n FROM bookmarks", one=True)["n"]

    def test_simpan_lalu_batal_dengan_tombol_yang_sama(self):
        response = self.save("thread", self.thread)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/forum/")
        self.assertEqual(self.n_bookmarks(), 1)
        self.save("thread", self.thread)
        self.assertEqual(self.n_bookmarks(), 0)

    def test_balasan_json_untuk_javascript(self):
        self.assertEqual(self.save("orang", self.sari, fetch=True).get_json(), {"saved": True})
        self.assertEqual(self.save("orang", self.sari, fetch=True).get_json(), {"saved": False})

    def test_halaman_tersimpan_menampilkan_ketiga_jenis(self):
        for kind, target in (("thread", self.thread), ("pengalaman", self.exp), ("orang", self.sari)):
            self.save(kind, target)
        page = self.client.get("/tersimpan?jenis=thread").get_data(as_text=True)
        self.assertIn("Tips lolos wawancara Tokopedia", page)
        self.assertIn("Data Analyst Intern", self.client.get("/tersimpan?jenis=pengalaman").get_data(as_text=True))
        self.assertIn("Sari Wulandari", self.client.get("/tersimpan?jenis=orang").get_data(as_text=True))

    def test_tombol_menunjukkan_status_tersimpan(self):
        page = self.client.get(f"/forum/t/{self.thread}").get_data(as_text=True)
        self.assertIn('aria-pressed="false"', page)
        self.save("thread", self.thread)
        page = self.client.get(f"/forum/t/{self.thread}").get_data(as_text=True)
        self.assertIn('aria-pressed="true"', page)
        # Di profil Sari ada tombol untuk menyimpan orangnya dan tiap kartu pengalamannya.
        profile = self.client.get(f"/mahasiswa/{self.sari}").get_data(as_text=True)
        self.assertIn(f"/tersimpan/orang/{self.sari}", profile)
        self.assertIn(f"/tersimpan/pengalaman/{self.exp}", profile)
        # Di profil sendiri tidak ada tombol Simpan.
        me = self.db("SELECT id FROM users WHERE email = 'budi@ui.ac.id'", one=True)["id"]
        self.assertNotIn("/tersimpan/orang/", self.client.get(f"/mahasiswa/{me}").get_data(as_text=True))

    def test_tidak_bisa_menyimpan_milik_sendiri_atau_yang_tidak_ada(self):
        me = self.db("SELECT id FROM users WHERE email = 'budi@ui.ac.id'", one=True)["id"]
        self.assertEqual(self.save("orang", me).status_code, 404)
        self.assertEqual(self.save("thread", 999).status_code, 404)
        self.assertEqual(self.save("jenis-aneh", 1).status_code, 404)
        self.assertEqual(self.n_bookmarks(), 0)

    def test_pengalaman_privat_tidak_bisa_disimpan_dan_hilang_dari_daftar(self):
        self.save("pengalaman", self.exp)
        self.db_exec("UPDATE experiences SET visibility = 'privat' WHERE id = ?", (self.exp,))
        page = self.client.get("/tersimpan?jenis=pengalaman").get_data(as_text=True)
        self.assertNotIn("Data Analyst Intern", page)
        # Batal simpan tetap boleh, tapi menyimpan ulang tidak.
        self.save("pengalaman", self.exp)
        self.assertEqual(self.save("pengalaman", self.exp).status_code, 404)

    def test_thread_yang_disembunyikan_moderator_tidak_tampil(self):
        self.save("thread", self.thread)
        self.db_exec("UPDATE threads SET is_hidden = 1 WHERE id = ?", (self.thread,))
        page = self.client.get("/tersimpan?jenis=thread").get_data(as_text=True)
        self.assertNotIn("Tips lolos wawancara Tokopedia", page)

    def test_simpanan_ikut_terhapus_bersama_isinya(self):
        for kind, target in (("thread", self.thread), ("pengalaman", self.exp), ("orang", self.sari)):
            self.save(kind, target)
        self.assertEqual(self.n_bookmarks(), 3)
        # Sari menghapus akunnya: thread, pengalaman, dan profilnya hilang, simpanan Budi ikut hilang.
        self.db_exec("DELETE FROM users WHERE id = ?", (self.sari,))
        self.assertEqual(self.n_bookmarks(), 0)

    def test_simpanan_bersifat_pribadi(self):
        self.save("thread", self.thread)
        self.logout()
        self.login(email="sari@ui.ac.id")
        page = self.client.get("/tersimpan?jenis=thread").get_data(as_text=True)
        self.assertNotIn("Tips lolos wawancara Tokopedia", page)

    def test_butuh_login(self):
        self.logout()
        self.assertEqual(self.client.get("/tersimpan").status_code, 302)
        self.assertEqual(self.save("thread", self.thread).status_code, 302)

    def db_exec(self, sql, params=()):
        from app.db import execute

        with self.app.app_context():
            execute(sql, params)
