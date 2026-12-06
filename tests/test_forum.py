"""Tes: Forum dan lampirannya."""

import io
import os
import unittest

from tests.base import BaseTest, png_bytes


class ForumTest(BaseTest):
    def setUp(self):
        super().setUp()
        self.register()
        self.login()
        self.category_id = self.db("SELECT id FROM categories WHERE slug = 'magang'", one=True)["id"]

    def create_thread(self, **extra):
        data = {
            "title": "Bagaimana cara mencari magang pertama?",
            "body": "Aku masih semester tiga dan bingung mulai dari mana.",
            "category_id": str(self.category_id),
        }
        data.update(extra)
        return self.client.post("/forum/buat", data=data)

    def test_buat_thread_dan_balas(self):
        self.create_thread()
        self.client.post("/forum/t/1/balas", data={"body": "Mulai dari proyek kecil."})
        self.client.post("/forum/t/1/balas", data={"body": "Setuju.", "parent_id": "1"})
        # Membalas "anak" tetap menempel ke balasan utama (maksimal dua tingkat).
        self.client.post("/forum/t/1/balas", data={"body": "Terima kasih.", "parent_id": "2"})
        parents = [row["parent_id"] for row in self.db("SELECT parent_id FROM replies ORDER BY id")]
        self.assertEqual(parents, [None, 1, 1])
        page = self.client.get("/forum/t/1").get_data(as_text=True)
        self.assertIn("Mulai dari proyek kecil.", page)
        self.assertIn("3 balasan", page)

    def search(self, q):
        return self.client.get("/forum/", query_string={"q": q}).get_data(as_text=True)

    def test_cari_thread(self):
        self.create_thread(title="Persiapan wawancara Tokopedia", body="Tahapnya ada tiga.")
        self.create_thread(title="Rekomendasi laptop kuliah", body="Untuk ngoding dan desain.")
        # Awalan kata cukup, huruf besar/kecil tidak berpengaruh, semua kata harus ada.
        page = self.search("TOKOP wawan")
        self.assertIn("Persiapan wawancara Tokopedia", page)
        self.assertNotIn("Rekomendasi laptop kuliah", page)
        # Isi thread ikut dicari.
        self.assertIn("Rekomendasi laptop kuliah", self.search("ngoding"))
        # Tanda baca dan kata khusus FTS5 tidak membuat error.
        for q in ['"', "AND OR", "laptop*(", "-", "NEAR(a b)"]:
            response = self.client.get("/forum/", query_string={"q": q})
            self.assertEqual(response.status_code, 200, q)

    def test_cari_mengikuti_edit_dan_hapus(self):
        self.create_thread(title="Judul lama sekali", body="Isi awal thread ini.")
        self.client.post("/forum/t/1/edit", data={
            "title": "Judul baru tentang kalkulus", "body": "Isi sudah diganti.",
            "category_id": str(self.category_id),
        })
        self.assertIn("Judul baru tentang kalkulus", self.search("kalkulus"))
        self.assertNotIn("Judul baru tentang kalkulus", self.search("lama"))
        self.client.post("/forum/t/1/hapus")
        self.assertNotIn("Judul baru tentang kalkulus", self.search("kalkulus"))

    def test_judul_terlalu_pendek(self):
        response = self.create_thread(title="Hai")
        self.assertIn("minimal 8 huruf", response.get_data(as_text=True))

    def test_suara_bolak_balik(self):
        self.create_thread()
        self.client.post("/forum/t/1/suara")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM votes", one=True)["n"], 1)
        self.client.post("/forum/t/1/suara")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM votes", one=True)["n"], 0)

    def test_anonim_menyembunyikan_nama(self):
        self.create_thread(is_anonymous="1")
        self.logout()
        self.register(email="sari@ui.ac.id", name="Sari Dewi")
        self.login(email="sari@ui.ac.id")
        page = self.client.get("/forum/t/1").get_data(as_text=True)
        self.assertIn("Anonim", page)
        self.assertNotIn("Budi Santoso", page)

    def test_kolom_kanan_thread(self):
        self.create_thread(title="Thread pertama tentang magang")
        self.create_thread(title="Thread kedua tentang magang")
        page = self.client.get("/forum/t/2").get_data(as_text=True)
        self.assertIn("Penulis", page)
        self.assertIn("Budi Santoso", page)
        self.assertIn("Diskusi lain di kategori ini", page)
        self.assertIn("Thread pertama tentang magang", page)

    def test_isi_tidak_bisa_menyisipkan_html(self):
        self.create_thread(body="<script>alert('xss')</script> isi biasa")
        page = self.client.get("/forum/t/1").get_data(as_text=True)
        self.assertNotIn("<script>alert", page)
        self.assertIn("&lt;script&gt;", page)

    def test_lapor_lalu_admin_menyembunyikan(self):
        self.create_thread()
        self.client.post("/forum/lapor", data={"thread_id": "1", "reason": "Isinya promosi judi."})
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM reports", one=True)["n"], 1)

        self.make_admin("budi@ui.ac.id")
        self.assertIn("Isinya promosi judi.", self.client.get("/admin/laporan").get_data(as_text=True))
        self.client.post("/admin/laporan/1/tindak", data={"action": "sembunyikan"})
        self.assertEqual(self.db("SELECT is_hidden FROM threads", one=True)["is_hidden"], 1)

        # Pengguna biasa tidak lagi bisa membuka thread yang disembunyikan.
        self.logout()
        self.register(email="sari@ui.ac.id", name="Sari Dewi")
        self.login(email="sari@ui.ac.id")
        self.assertEqual(self.client.get("/forum/t/1").status_code, 404)

    def test_hanya_penulis_yang_bisa_menghapus(self):
        self.create_thread()
        self.logout()
        self.register(email="sari@ui.ac.id", name="Sari Dewi")
        self.login(email="sari@ui.ac.id")
        self.assertEqual(self.client.post("/forum/t/1/hapus").status_code, 403)
        self.assertEqual(self.client.get("/forum/t/1/edit").status_code, 403)


if __name__ == "__main__":
    unittest.main()


class ForumAttachmentTest(BaseTest):
    """Lampiran foto dan PDF di thread dan balasan forum."""

    def setUp(self):
        super().setUp()
        self.register()
        self.login()
        self.category_id = self.db("SELECT id FROM categories LIMIT 1", one=True)["id"]

    def create_thread(self, files):
        return self.client.post("/forum/buat", data={
            "category_id": str(self.category_id), "title": "Tanya soal magang data",
            "body": "Ada yang punya pengalaman magang data analyst?", "files": files,
        }, content_type="multipart/form-data")

    def test_thread_dengan_foto_dan_pdf(self):
        response = self.create_thread([(io.BytesIO(png_bytes()), "foto.png"),
                                       (io.BytesIO(b"%PDF-1.4 isi"), "catatan.pdf")])
        self.assertEqual(response.status_code, 302)
        rows = self.db("SELECT kind, original_name FROM attachments ORDER BY id")
        self.assertEqual([(r["kind"], r["original_name"]) for r in rows], [("image", "foto.png"), ("pdf", "catatan.pdf")])
        page = self.client.get("/forum/t/1").get_data(as_text=True)
        self.assertIn("catatan.pdf", page)
        stored = self.db("SELECT stored_name FROM attachments WHERE kind = 'image'", one=True)["stored_name"]
        self.assertTrue(stored.endswith(".jpg"))  # foto ditulis ulang sebagai JPEG
        with self.client.get(f"/media/forum/{stored}") as media:
            self.assertEqual(media.status_code, 200)

    def test_file_palsu_ditolak(self):
        response = self.create_thread([(io.BytesIO(b"<script>alert(1)</script>"), "foto.png")])
        self.assertEqual(response.status_code, 200)  # form tampil lagi dengan pesan error
        self.assertIn("bukan foto", response.get_data(as_text=True))
        self.assertIsNone(self.db("SELECT 1 FROM threads", one=True))

    def test_lebih_dari_empat_file_ditolak(self):
        files = [(io.BytesIO(png_bytes()), f"f{i}.png") for i in range(5)]
        self.assertIn("maksimal 4", self.create_thread(files).get_data(as_text=True))

    def test_balasan_boleh_hanya_foto(self):
        self.create_thread([])
        self.client.post("/forum/t/1/balas", data={"body": "", "files": [(io.BytesIO(png_bytes()), "a.png")]},
                         content_type="multipart/form-data")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM attachments WHERE reply_id IS NOT NULL", one=True)["n"], 1)

    def test_lampiran_forum_tertutup_untuk_tamu(self):
        self.create_thread([(io.BytesIO(png_bytes()), "foto.png")])
        stored = self.db("SELECT stored_name FROM attachments", one=True)["stored_name"]
        self.logout()
        with self.client.get(f"/media/forum/{stored}") as media:
            self.assertEqual(media.status_code, 403)

    def test_hapus_thread_menghapus_file(self):
        self.create_thread([(io.BytesIO(png_bytes()), "foto.png")])
        stored = self.db("SELECT stored_name FROM attachments", one=True)["stored_name"]
        path = os.path.join(self.tmp, "uploads", "forum", stored)
        self.assertTrue(os.path.exists(path))
        self.client.post("/forum/t/1/hapus")
        self.assertFalse(os.path.exists(path))
