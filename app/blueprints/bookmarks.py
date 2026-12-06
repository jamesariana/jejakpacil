"""Simpanan (bookmark): tandai thread, pengalaman, atau orang untuk dibuka lagi nanti.

- POST /tersimpan/<jenis>/<id> menyimpan atau membatalkan simpanan (tombol yang sama).
  Dari JavaScript (form.js bagian 17) balasannya JSON, tanpa JavaScript halaman dimuat ulang.
- GET /tersimpan menampilkan semua simpanan milik pengguna, dipisah per jenis.

Simpanan bersifat pribadi: tidak ada orang lain yang bisa melihat apa yang kamu simpan,
dan pemilik thread/pengalaman/profil tidak diberi tahu.
"""

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, url_for

from ..db import execute, query
from ..queries import EXP_SELECT, visibility_sql
from ..security import is_admin, login_required
from ..utils import is_safe_next

bp = Blueprint("bookmarks", __name__, url_prefix="/tersimpan")

# Jenis simpanan di alamat (URL) -> kolom di tabel bookmarks.
KINDS = {"thread": "thread_id", "pengalaman": "experience_id", "orang": "person_id"}


def saved_keys():
    """Semua simpanan pengguna yang sedang masuk, sebagai himpunan (jenis, id).

    Diambil sekali per request lalu disimpan di g, supaya halaman dengan banyak kartu
    (misalnya Jelajahi) tetap hanya menjalankan satu query.
    """
    if g.user is None:
        return set()
    if "saved_keys" not in g:
        rows = query("SELECT thread_id, experience_id, person_id FROM bookmarks WHERE user_id = ?", (g.user["id"],))
        keys = set()
        for row in rows:
            for kind, column in KINDS.items():
                if row[column] is not None:
                    keys.add((kind, row[column]))
        g.saved_keys = keys
    return g.saved_keys


def is_saved(kind, target_id):
    """Dipakai di template (macro save_button): apakah hal ini sudah disimpan?"""
    return (kind, target_id) in saved_keys()


def _can_see(kind, target_id):
    """Hanya hal yang boleh dilihat pengguna yang bisa disimpan, dan bukan milik sendiri."""
    me = g.user["id"]
    if kind == "thread":
        row = query("SELECT author_id, is_hidden FROM threads WHERE id = ?", (target_id,), one=True)
        return row is not None and row["author_id"] != me and (not row["is_hidden"] or is_admin())
    if kind == "pengalaman":
        vis_sql, params = visibility_sql("e")
        row = query(f"SELECT e.user_id FROM experiences e WHERE e.id = ? AND {vis_sql}", [target_id] + params, one=True)
        return row is not None and row["user_id"] != me
    row = query("SELECT id FROM users WHERE id = ? AND is_verified = 1", (target_id,), one=True)
    return row is not None and target_id != me


@bp.route("/<kind>/<int:target_id>", methods=("POST",))
@login_required
def toggle(kind, target_id):
    column = KINDS.get(kind)
    if column is None:
        abort(404)
    existing = query(
        f"SELECT id FROM bookmarks WHERE user_id = ? AND {column} = ?", (g.user["id"], target_id), one=True
    )
    if existing:
        # Membatalkan simpanan selalu boleh, walaupun isinya sudah tidak bisa dilihat lagi.
        execute("DELETE FROM bookmarks WHERE id = ?", (existing["id"],))
        saved = False
    else:
        if not _can_see(kind, target_id):
            abort(404)
        execute(f"INSERT INTO bookmarks (user_id, {column}) VALUES (?, ?)", (g.user["id"], target_id))
        saved = True

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(saved=saved)
    flash("Disimpan. Lihat semua simpananmu di menu Tersimpan." if saved else "Simpanan dihapus.", "success")
    target = request.form.get("next", "")
    return redirect(target if is_safe_next(target) else url_for("bookmarks.index"))


@bp.route("")
@login_required
def index():
    me = g.user["id"]
    # Thread: yang disembunyikan moderator tidak ditampilkan (kecuali untuk admin).
    threads = query(
        f"""SELECT t.id, t.title, t.created_at, t.is_anonymous, u.full_name,
                   cat.name AS category_name, b.created_at AS saved_at,
                   (SELECT COUNT(*) FROM replies r WHERE r.thread_id = t.id AND r.is_hidden = 0) AS n_replies
              FROM bookmarks b
              JOIN threads t ON t.id = b.thread_id
              JOIN users u ON u.id = t.author_id
              JOIN categories cat ON cat.id = t.category_id
             WHERE b.user_id = ? {'' if is_admin() else 'AND t.is_hidden = 0'}
             ORDER BY b.created_at DESC, b.id DESC""",
        (me,),
    )
    # Pengalaman: aturan privasi tetap berlaku. Kalau pemiliknya mengubah jadi privat,
    # pengalaman itu hilang dari daftar ini (simpanannya tetap ada, muncul lagi kalau dibuka).
    vis_sql, vis_params = visibility_sql("e")
    experiences = query(
        f"""{EXP_SELECT} JOIN bookmarks b ON b.experience_id = e.id
             WHERE b.user_id = ? AND {vis_sql}
             ORDER BY b.created_at DESC, b.id DESC""",
        [me] + vis_params,
    )
    people = query(
        """SELECT u.id, u.full_name, u.photo, u.prodi, u.angkatan, u.status, u.open_to_questions
             FROM bookmarks b JOIN users u ON u.id = b.person_id
            WHERE b.user_id = ? AND u.is_verified = 1
            ORDER BY b.created_at DESC, b.id DESC""",
        (me,),
    )
    tab = request.args.get("jenis")
    if tab not in KINDS:
        # Buka tab pertama yang ada isinya.
        tab = next((k for k, rows in (("thread", threads), ("pengalaman", experiences), ("orang", people)) if rows), "thread")
    return render_template(
        "bookmarks/index.html", tab=tab, threads=threads, experiences=experiences, people=people
    )
