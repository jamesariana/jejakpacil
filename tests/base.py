"""Pembantu bersama untuk semua file tes.

Jalankan semua tes dari folder proyek dengan:  python -m unittest discover -s tests -v
Satu file saja:                                  python -m unittest tests.test_forum -v

Setiap tes memakai database dan folder unggahan sementara, jadi data asli tidak tersentuh.
"""

import io
import os
import shutil
import tempfile
import unittest

from PIL import Image

from app import create_app
from app.db import execute, query
from app.security import make_verify_token


def png_bytes(color="blue"):
    """Gambar PNG kecil yang valid, untuk menguji unggahan."""
    buffer = io.BytesIO()
    Image.new("RGB", (40, 40), color).save(buffer, format="PNG")
    return buffer.getvalue()


class BaseTest(unittest.TestCase):
    csrf_enabled = False

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "kunci-tes",
            "DATABASE": os.path.join(self.tmp, "tes.sqlite3"),
            "UPLOAD_FOLDER": os.path.join(self.tmp, "uploads"),
            "CSRF_ENABLED": self.csrf_enabled,
            "LOGO_FETCH_ENABLED": False,  # tes tidak boleh bergantung pada internet
        })
        self.client = self.app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    # ----- pembantu -----

    def register(self, email="budi@ui.ac.id", name="Budi Santoso", verify=True, **extra):
        data = {
            "full_name": name, "email": email, "password": "rahasia123", "password2": "rahasia123",
            "prodi": "Sistem Informasi", "angkatan": "2024", "status": "aktif",
        }
        data.update(extra)
        response = self.client.post("/daftar", data=data)
        if verify:
            with self.app.test_request_context():
                token = make_verify_token(email)
            self.client.get(f"/verifikasi/{token}")
        return response

    def login(self, email="budi@ui.ac.id", password="rahasia123"):
        return self.client.post("/masuk", data={"email": email, "password": password})

    def logout(self):
        return self.client.post("/keluar")

    def make_admin(self, email):
        with self.app.app_context():
            execute("UPDATE users SET role = 'admin' WHERE email = ?", (email,))

    def add_experience(self, follow_redirects=False, **extra):
        data = {
            "company_name": "Tokopedia", "company_website": "tokopedia.com",
            "position": "Software Engineer Intern", "type": "magang",
            "start_date": "2025-06", "end_date": "2025-08", "location": "Jakarta",
            "work_mode": "hybrid", "how_obtained": "portal", "visibility": "publik",
            "skills": "Python, python, SQL", "role_category": "swe_backend",
        }
        data.update(extra)
        return self.client.post(
            "/pengalaman/tambah", data=data, content_type="multipart/form-data", follow_redirects=follow_redirects
        )

    def db(self, sql, params=(), one=False):
        with self.app.app_context():
            return query(sql, params, one=one)
