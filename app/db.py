"""Koneksi dan fungsi bantu database SQLite.

Satu request memakai satu koneksi yang disimpan di `g` (objek milik Flask yang
hidup selama satu request), lalu ditutup otomatis saat request selesai.
"""

import sqlite3

from flask import current_app, g

from .constants import DEFAULT_CATEGORIES


def get_db():
    """Ambil koneksi database untuk request ini (dibuat sekali, lalu dipakai ulang)."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row  # baris bisa diakses dengan nama kolom: row["email"]
        g.db.execute("PRAGMA foreign_keys = ON")  # SQLite tidak mengaktifkannya secara bawaan
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=(), one=False):
    """Jalankan SELECT. Dengan one=True mengembalikan satu baris atau None."""
    rows = get_db().execute(sql, params).fetchall()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=()):
    """Jalankan INSERT/UPDATE/DELETE, simpan (commit), dan kembalikan id baris baru."""
    db = get_db()
    cursor = db.execute(sql, params)
    db.commit()
    return cursor.lastrowid


# ----- Migrasi -----
#
# schema.sql selalu berisi bentuk database TERBARU dan dipakai untuk database baru.
# Database lama (misalnya yang sudah berisi data di PythonAnywhere atau laptop anggota
# kelompok) diperbarui lewat daftar MIGRATIONS di bawah, tanpa menghapus datanya.
#
# SQLite menyimpan satu angka di file database, `PRAGMA user_version`. Di sini angka itu
# berarti "sudah berapa migrasi yang dijalankan". Saat aplikasi mulai, migrasi yang belum
# dijalankan dikerjakan berurutan, lalu angkanya dinaikkan.
#
# Cara mengubah struktur database:
#   1. Ubah schema.sql (supaya database baru langsung punya bentuk terbaru).
#   2. Tambahkan satu fungsi migrasi di AKHIR daftar MIGRATIONS (untuk database lama).
#   3. Jangan pernah mengubah atau menghapus migrasi yang sudah ada di Git, karena
#      database orang lain mungkin sudah menjalankannya.
#
# Tabel BARU tidak perlu migrasi: cukup tambahkan CREATE TABLE IF NOT EXISTS di schema.sql.
# schema.sql dijalankan setiap aplikasi mulai, jadi database lama ikut mendapat tabelnya.
# Migrasi hanya untuk mengubah tabel yang sudah ada (menambah kolom, mengisi ulang data).


# Kolom yang ditambahkan sebelum ada sistem migrasi bernomor.
OLD_NEW_COLUMNS = {
    "users": {
        "open_to_questions": "INTEGER NOT NULL DEFAULT 0",
        "open_note": "TEXT NOT NULL DEFAULT ''",
    },
    "experiences": {
        "role_category": "TEXT",
        "selection_stages": "TEXT",
        "selection_weeks": "INTEGER",
        "selection_difficulty": "INTEGER",
        "selection_questions": "TEXT",
        "selection_tips": "TEXT",
    },
    "messages": {
        "reply_to_id": "INTEGER REFERENCES messages (id) ON DELETE SET NULL",
        "edited_at": "TEXT",
        "deleted_at": "TEXT",
        "updated_at": "TEXT",
    },
}


def add_column_if_missing(db, table, name, definition):
    """Tambah kolom kalau belum ada. Aman dijalankan berkali-kali."""
    existing = {row[1] for row in db.execute(f"PRAGMA table_info({table})")}
    if name not in existing:
        db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")


def _m001_old_columns(db):
    """Kolom-kolom yang dulu ditambahkan lewat NEW_COLUMNS."""
    for table, columns in OLD_NEW_COLUMNS.items():
        for name, definition in columns.items():
            add_column_if_missing(db, table, name, definition)


def _m002_forum_search_index(db):
    """Isi indeks pencarian forum (threads_fts) dengan thread yang sudah ada.

    Tabel dan trigger-nya sudah dibuat oleh schema.sql; untuk database lama tabelnya
    masih kosong, jadi diisi ulang dari tabel threads.
    """
    db.execute("INSERT INTO threads_fts (threads_fts) VALUES ('rebuild')")


def _m003_email_notifications(db):
    """Pengaturan notifikasi email (lihat email_digest.py).

    Pengguna lama dianggap "baru saja dikirimi email", supaya email pertama mereka hanya
    berisi hal yang terjadi SETELAH fitur ini dipasang, bukan semua notifikasi lama.
    """
    add_column_if_missing(db, "users", "email_notifications", "INTEGER NOT NULL DEFAULT 1")
    add_column_if_missing(db, "users", "email_notified_at", "TEXT")
    db.execute("UPDATE users SET email_notified_at = CURRENT_TIMESTAMP WHERE email_notified_at IS NULL")


MIGRATIONS = [
    _m001_old_columns,
    _m002_forum_search_index,
    _m003_email_notifications,
]


def schema_version(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


def _set_schema_version(db, version):
    # PRAGMA tidak bisa memakai parameter "?", jadi angkanya dipastikan int dulu.
    db.execute(f"PRAGMA user_version = {int(version)}")


def run_migrations(db):
    """Jalankan migrasi yang belum pernah dijalankan di database ini."""
    for version in range(schema_version(db), len(MIGRATIONS)):
        MIGRATIONS[version](db)
        _set_schema_version(db, version + 1)
        db.commit()


def init_db():
    """Buat tabel yang belum ada, jalankan migrasi, dan isi kategori forum bawaan."""
    db = get_db()
    is_new = db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'users'").fetchone() is None
    with current_app.open_resource("schema.sql") as file:
        db.executescript(file.read().decode("utf-8"))
    if is_new:
        # Database baru dibuat langsung dari schema.sql terbaru, jadi tidak perlu migrasi.
        _set_schema_version(db, len(MIGRATIONS))
    else:
        run_migrations(db)
    for position, (slug, name, description) in enumerate(DEFAULT_CATEGORIES):
        db.execute(
            "INSERT OR IGNORE INTO categories (slug, name, description, position) VALUES (?, ?, ?, ?)",
            (slug, name, description, position),
        )
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
