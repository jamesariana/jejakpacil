"""Tes: migrasi database dan perintah backup-db."""

import os
import sqlite3

from app.db import MIGRATIONS
from tests.base import BaseTest


class MigrationTest(BaseTest):
    def version(self):
        return self.db("PRAGMA user_version", one=True)[0]

    def test_database_baru_langsung_versi_terbaru(self):
        self.assertEqual(self.version(), len(MIGRATIONS))

    def make_old_database(self):
        """Ubah database tes jadi seperti buatan versi lama: tanpa indeks pencarian, versi 0."""
        self.register()
        self.login()
        category_id = self.db("SELECT id FROM categories WHERE slug = 'magang'", one=True)["id"]
        self.client.post("/forum/buat", data={
            "title": "Thread dari sebelum ada migrasi", "body": "Isinya tentang magang.",
            "category_id": str(category_id),
        })
        path = self.app.config["DATABASE"]
        db = sqlite3.connect(path)
        db.executescript("""
            DROP TRIGGER threads_fts_insert;
            DROP TRIGGER threads_fts_delete;
            DROP TRIGGER threads_fts_update;
            DROP TABLE threads_fts;
            ALTER TABLE users DROP COLUMN open_note;
            PRAGMA user_version = 0;
        """)
        db.close()

    def test_database_lama_dimigrasi_tanpa_kehilangan_data(self):
        self.make_old_database()
        from app import create_app

        # Membuat aplikasi baru dengan file database yang sama menjalankan init_db() lagi.
        app = create_app({**self.app.config, "TESTING": True})
        client = app.test_client()
        client.post("/masuk", data={"email": "budi@ui.ac.id", "password": "rahasia123"})
        with app.app_context():
            from app.db import query
            self.assertEqual(query("PRAGMA user_version", one=True)[0], len(MIGRATIONS))
            columns = {row[1] for row in query("PRAGMA table_info(users)")}
            self.assertIn("open_note", columns)
        page = client.get("/forum/", query_string={"q": "sebelum migrasi"}).get_data(as_text=True)
        self.assertIn("Thread dari sebelum ada migrasi", page)

    def test_migrasi_tidak_dijalankan_dua_kali(self):
        from app import create_app

        create_app({**self.app.config, "TESTING": True})
        create_app({**self.app.config, "TESTING": True})
        self.assertEqual(self.version(), len(MIGRATIONS))


class BackupTest(BaseTest):
    def test_backup_db(self):
        self.register()
        self.app.instance_path = self.tmp
        runner = self.app.test_cli_runner()
        result = runner.invoke(args=["backup-db"])
        self.assertEqual(result.exit_code, 0, result.output)
        folder = os.path.join(self.tmp, "backups")
        files = os.listdir(folder)
        self.assertEqual(len(files), 1)
        copy = sqlite3.connect(os.path.join(folder, files[0]))
        self.assertEqual(copy.execute("SELECT email FROM users").fetchall(), [("budi@ui.ac.id",)])
        copy.close()

    def test_backup_menghapus_cadangan_lama(self):
        self.app.instance_path = self.tmp
        folder = os.path.join(self.tmp, "backups")
        os.makedirs(folder)
        for day in ("01", "02", "03"):
            open(os.path.join(folder, f"jejakpacil-202601{day}-000000.sqlite3"), "w").close()
        result = self.app.test_cli_runner().invoke(args=["backup-db", "--keep", "2"])
        self.assertEqual(result.exit_code, 0, result.output)
        files = sorted(os.listdir(folder))
        self.assertEqual(len(files), 2)
        self.assertNotIn("jejakpacil-20260101-000000.sqlite3", files)
        self.assertNotIn("jejakpacil-20260102-000000.sqlite3", files)
