"""Tes: Notifikasi lewat email (email_digest.py dan perintah email-notifikasi)."""

import sqlite3
from unittest import mock

from tests.base import BaseTest


class EmailDigestTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.register(email="budi@ui.ac.id", name="Budi Santoso")      # id 1, penulis thread
        self.register(email="sari@ui.ac.id", name="Sari Wulandari")    # id 2
        self.category_id = self.db("SELECT id FROM categories WHERE slug = 'magang'", one=True)["id"]
        self.login()
        self.client.post("/forum/buat", data={
            "title": "Cara lolos magang Tokopedia?", "body": "Mohon sarannya.", "category_id": str(self.category_id),
        })
        self.thread = self.db("SELECT id FROM threads", one=True)["id"]
        self.logout()

    # ----- pembantu -----

    def as_sari(self):
        self.login(email="sari@ui.ac.id")

    def backdate(self):
        """Mundurkan waktu semua notifikasi dan pesan 1 menit, supaya lolos batas `until`."""
        self.sql("UPDATE notifications SET updated_at = datetime('now', '-1 minute')")
        self.sql("UPDATE messages SET created_at = datetime('now', '-1 minute')")

    def sql(self, statement, params=()):
        from app.db import execute

        with self.app.app_context():
            execute(statement, params)

    def run_digest(self, sent_ok=True):
        """Jalankan pengiriman dengan send_mail tiruan. Mengembalikan daftar (to, subject, body)."""
        from app import email_digest

        outbox = []

        def fake_send(to, subject, body):
            outbox.append((to, subject, body))
            return sent_ok

        with self.app.app_context(), mock.patch.object(email_digest, "send_mail", fake_send):
            email_digest.run(echo=lambda *_: None)
        return outbox

    # ----- tes -----

    def test_balasan_forum_dikirim_ke_penulis_thread(self):
        self.as_sari()
        self.client.post(f"/forum/t/{self.thread}/balas", data={"body": "Latihan studi kasus dulu."})
        self.backdate()
        outbox = self.run_digest()
        self.assertEqual(len(outbox), 1)
        to, subject, body = outbox[0]
        self.assertEqual(to, "budi@ui.ac.id")
        self.assertIn("1 notifikasi baru", subject)
        self.assertIn("Sari Wulandari membalas thread-mu “Cara lolos magang Tokopedia?”.", body)
        self.assertIn("http://127.0.0.1:5000/notifikasi/", body)    # tautan lengkap memakai SITE_URL
        self.assertIn("/notifikasi/email/berhenti/", body)           # tautan berhenti langganan

    def test_tidak_dikirim_dua_kali(self):
        self.as_sari()
        self.client.post(f"/forum/t/{self.thread}/balas", data={"body": "Balasan pertama."})
        self.backdate()
        self.assertEqual(len(self.run_digest()), 1)
        self.assertEqual(self.run_digest(), [])

    def test_chat_baru_digabung_per_pengirim(self):
        self.as_sari()
        response = self.client.post("/pesan/mulai/1")
        conversation_id = int(response.headers["Location"].rsplit("/", 1)[1])
        for text in ("Halo kak!", "Boleh tanya soal magang?"):
            self.client.post(f"/pesan/{conversation_id}/kirim", data={"body": text})
        self.backdate()
        to, subject, body = self.run_digest()[0]
        self.assertEqual(to, "budi@ui.ac.id")
        self.assertIn("2 pesan baru", subject)
        self.assertIn(f"Sari Wulandari mengirim 2 pesan: http://127.0.0.1:5000/pesan/{conversation_id}", body)

    def test_yang_sudah_dibaca_atau_suara_tidak_dikirim(self):
        self.as_sari()
        self.client.post(f"/forum/t/{self.thread}/suara")  # suara: tidak dikirim lewat email
        self.client.post(f"/forum/t/{self.thread}/balas", data={"body": "Balasan."})
        self.sql("UPDATE notifications SET is_read = 1 WHERE kind = 'balasan_thread'")  # sudah dibaca di web
        self.backdate()
        self.assertEqual(self.run_digest(), [])

    def test_pengguna_yang_mematikan_email_dilewati(self):
        self.sql("UPDATE users SET email_notifications = 0 WHERE email = 'budi@ui.ac.id'")
        self.as_sari()
        self.client.post(f"/forum/t/{self.thread}/balas", data={"body": "Balasan."})
        self.backdate()
        self.assertEqual(self.run_digest(), [])

    def test_gagal_kirim_dicoba_lagi_berikutnya(self):
        self.as_sari()
        self.client.post(f"/forum/t/{self.thread}/balas", data={"body": "Balasan."})
        self.backdate()
        self.assertEqual(len(self.run_digest(sent_ok=False)), 1)
        self.assertIsNone(self.db("SELECT email_notified_at FROM users WHERE id = 1", one=True)["email_notified_at"])
        self.assertEqual(len(self.run_digest()), 1)  # dicoba lagi dan berhasil

    def test_berhenti_langganan_lewat_tautan(self):
        from app.email_digest import make_unsubscribe_token

        with self.app.test_request_context():
            token = make_unsubscribe_token(1)
        page = self.client.get(f"/notifikasi/email/berhenti/{token}").get_data(as_text=True)
        self.assertIn("Berhenti menerima email?", page)
        self.assertEqual(self.db("SELECT email_notifications FROM users WHERE id = 1", one=True)["email_notifications"], 1)
        page = self.client.post(f"/notifikasi/email/berhenti/{token}").get_data(as_text=True)
        self.assertIn("Notifikasi email dimatikan", page)
        self.assertEqual(self.db("SELECT email_notifications FROM users WHERE id = 1", one=True)["email_notifications"], 0)
        self.assertEqual(self.client.get("/notifikasi/email/berhenti/token-palsu").status_code, 404)

    def test_pengaturan_di_edit_profil(self):
        self.login()
        page = self.client.get("/profil/edit").get_data(as_text=True)
        self.assertIn('name="email_notifications" value="1" checked', page)

    def test_perintah_terminal(self):
        runner = self.app.test_cli_runner()
        result = runner.invoke(args=["email-notifikasi"])
        self.assertNotEqual(result.exit_code, 0)  # MAIL_SERVER belum diisi di tes
        self.assertIn("--coba", result.output)
        self.as_sari()
        self.client.post(f"/forum/t/{self.thread}/balas", data={"body": "Balasan."})
        self.backdate()
        result = runner.invoke(args=["email-notifikasi", "--coba"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("Untuk: budi@ui.ac.id", result.output)
        self.assertIn("1 email disiapkan", result.output)
        # --coba tidak mencatat apa pun, jadi email sungguhan nanti tetap berisi balasan ini.
        self.assertIsNone(self.db("SELECT email_notified_at FROM users WHERE id = 1", one=True)["email_notified_at"])


class EmailMigrationTest(BaseTest):
    def test_pengguna_lama_tidak_dikirimi_notifikasi_lama(self):
        """Migrasi 003: pengguna yang sudah ada dianggap baru saja dikirimi email."""
        self.register()
        path = self.app.config["DATABASE"]
        db = sqlite3.connect(path)
        db.executescript("""
            ALTER TABLE users DROP COLUMN email_notified_at;
            ALTER TABLE users DROP COLUMN email_notifications;
            PRAGMA user_version = 2;
        """)
        db.close()
        from app import create_app

        create_app({**self.app.config, "TESTING": True})
        row = self.db("SELECT email_notifications, email_notified_at FROM users", one=True)
        self.assertEqual(row["email_notifications"], 1)
        self.assertIsNotNone(row["email_notified_at"])
