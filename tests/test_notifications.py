"""Tes: Notifikasi."""



from tests.base import BaseTest


class NotificationTest(BaseTest):
    """Notifikasi: balasan, suara, keputusan admin, dan halaman /notifikasi."""

    def setUp(self):
        super().setUp()
        self.register(email="budi@ui.ac.id", name="Budi Santoso")      # penulis thread
        self.register(email="sari@ui.ac.id", name="Sari Wulandari")
        self.register(email="tono@ui.ac.id", name="Tono Prasetyo")
        self.login()
        category_id = self.db("SELECT id FROM categories LIMIT 1", one=True)["id"]
        self.client.post("/forum/buat", data={
            "category_id": str(category_id), "title": "Tips wawancara teknis",
            "body": "Ada tips untuk wawancara teknis pertama?"})
        self.thread_id = self.db("SELECT id FROM threads", one=True)["id"]

    def switch(self, email):
        self.logout()
        self.login(email=email)

    def notifications_for(self, email):
        return self.db(
            "SELECT n.* FROM notifications n JOIN users u ON u.id = n.user_id WHERE u.email = ? ORDER BY n.id", (email,))

    def test_balasan_ke_thread(self):
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Balasanku sendiri"})
        self.assertEqual(self.notifications_for("budi@ui.ac.id"), [])  # membalas thread sendiri: tidak ada notifikasi
        self.switch("sari@ui.ac.id")
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Latihan soal di LeetCode"})
        rows = self.notifications_for("budi@ui.ac.id")
        self.assertEqual([r["kind"] for r in rows], ["balasan_thread"])
        self.switch("budi@ui.ac.id")
        page = self.client.get("/notifikasi/").get_data(as_text=True)
        self.assertIn("Sari Wulandari membalas thread-mu", page)

    def test_balasan_anonim_tidak_membuka_nama(self):
        self.switch("sari@ui.ac.id")
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Rahasia", "is_anonymous": "1"})
        self.switch("budi@ui.ac.id")
        page = self.client.get("/notifikasi/").get_data(as_text=True)
        self.assertIn("Seseorang (anonim)", page)
        self.assertNotIn("Sari Wulandari", page)
        # Identitas pengirim anonim bahkan tidak disimpan di tabel notifikasi.
        self.assertIsNone(self.notifications_for("budi@ui.ac.id")[0]["actor_id"])

    def test_balasan_ke_komentar(self):
        self.switch("sari@ui.ac.id")
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Komentar Sari"})
        reply_id = self.db("SELECT id FROM replies", one=True)["id"]
        self.switch("tono@ui.ac.id")
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Setuju", "parent_id": str(reply_id)})
        self.assertEqual([r["kind"] for r in self.notifications_for("sari@ui.ac.id")], ["balasan_komentar"])
        self.assertEqual([r["kind"] for r in self.notifications_for("budi@ui.ac.id")],
                         ["balasan_thread", "balasan_thread"])

    def test_suara_digabung(self):
        for email in ("sari@ui.ac.id", "tono@ui.ac.id"):
            self.switch(email)
            self.client.post(f"/forum/t/{self.thread_id}/suara")
        self.client.post(f"/forum/t/{self.thread_id}/suara")  # Tono mencabut suara
        self.client.post(f"/forum/t/{self.thread_id}/suara")  # lalu memberi lagi: tidak dihitung dua kali
        rows = self.notifications_for("budi@ui.ac.id")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["count"], 2)
        self.switch("budi@ui.ac.id")
        self.assertIn("dan 1 orang lainnya memberi suara", self.client.get("/notifikasi/").get_data(as_text=True))

    def test_buka_notifikasi_menandai_dibaca(self):
        self.switch("sari@ui.ac.id")
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Halo"})
        notification_id = self.notifications_for("budi@ui.ac.id")[0]["id"]
        self.assertEqual(self.client.get(f"/notifikasi/{notification_id}/buka").status_code, 404)  # bukan milik Sari
        self.switch("budi@ui.ac.id")
        self.assertEqual(self.client.get("/notifikasi/jumlah").get_json()["notifications"], 1)
        response = self.client.get(f"/notifikasi/{notification_id}/buka")
        self.assertIn(f"/forum/t/{self.thread_id}#balasan-", response.headers["Location"])
        self.assertEqual(self.client.get("/notifikasi/jumlah").get_json()["notifications"], 0)

    def test_tandai_semua_dibaca(self):
        self.switch("sari@ui.ac.id")
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Satu"})
        self.client.post(f"/forum/t/{self.thread_id}/suara")
        self.switch("budi@ui.ac.id")
        self.client.post("/notifikasi/tandai-dibaca")
        self.assertEqual(self.client.get("/notifikasi/jumlah").get_json()["notifications"], 0)

    def test_keputusan_admin(self):
        self.add_experience(company_name="Startup Baru", company_website="startupbaru.id")
        experience_id = self.db("SELECT id FROM experiences", one=True)["id"]
        company_id = self.db("SELECT id FROM companies WHERE name = 'Startup Baru'", one=True)["id"]
        self.make_admin("tono@ui.ac.id")
        self.switch("tono@ui.ac.id")
        self.client.post(f"/admin/pengalaman/{experience_id}/putuskan", data={"decision": "ditolak"})
        self.client.post(f"/admin/perusahaan/{company_id}/setujui")
        kinds = [r["kind"] for r in self.notifications_for("budi@ui.ac.id")]
        self.assertEqual(kinds, ["verifikasi_ditolak", "perusahaan_disetujui"])
        self.switch("budi@ui.ac.id")
        page = self.client.get("/notifikasi/").get_data(as_text=True)
        self.assertIn("Software Engineer Intern di Startup Baru ditolak", page)
        self.assertIn("Startup Baru, perusahaan yang kamu tambahkan", page)

    def test_lonceng_di_navbar(self):
        self.switch("sari@ui.ac.id")
        self.client.post(f"/forum/t/{self.thread_id}/balas", data={"body": "Halo"})
        self.switch("budi@ui.ac.id")
        self.assertRegex(self.client.get("/").get_data(as_text=True), r"data-notification-count>\s*1\s*<")
