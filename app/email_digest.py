"""Notifikasi lewat email: ringkasan balasan forum, chat baru, dan keputusan admin.

Kenapa ringkasan, bukan satu email per kejadian?
- Mengirim email butuh 1-3 detik. Kalau dikirim saat seseorang membalas thread, halaman
  orang itu ikut menunggu, dan kalau server Gmail lambat, halamannya bisa gagal.
- Thread yang ramai bisa mendapat puluhan balasan. Satu ringkasan jauh lebih nyaman
  dibaca daripada puluhan email.

Cara kerjanya: perintah `flask --app run.py email-notifikasi` dijadwalkan di PythonAnywhere
(lihat DEPLOY.md). Setiap kali dijalankan, untuk setiap pengguna yang menyalakan notifikasi
email, perintah ini mengumpulkan hal yang BARU sejak email terakhirnya:

- notifikasi yang belum dibaca (balasan, keputusan verifikasi, dsb.; notifikasi "suara"
  tidak dikirim karena tidak mendesak), dan
- pesan chat yang belum dibaca, digabung per pengirim.

Kalau ada isinya, satu email dikirim lalu users.email_notified_at diperbarui. Kalau tidak
ada yang baru, pengguna itu dilewati. Pengguna yang sudah membaca semuanya di website
juga tidak dikirimi email, karena yang diambil hanya yang belum dibaca.
"""

from dataclasses import dataclass, field

from flask import current_app, url_for
from itsdangerous import BadSignature, URLSafeSerializer

from .db import execute, query
from .mailer import send_mail

# Jenis notifikasi yang ikut dikirim lewat email. "suara" sengaja tidak dimasukkan.
EMAIL_KINDS = (
    "balasan_thread",
    "balasan_komentar",
    "verifikasi_diterima",
    "verifikasi_ditolak",
    "perusahaan_disetujui",
    "konten_disembunyikan",
)
MAX_ITEMS = 10  # paling banyak 10 notifikasi ditulis satu per satu; sisanya disebut jumlahnya saja


# ---------- Tautan berhenti langganan ----------
# Ditandatangani dengan SECRET_KEY, jadi tidak bisa dibuat orang lain untuk mematikan
# notifikasi pengguna lain. Tidak kedaluwarsa, supaya email lama pun tetap bisa dipakai.

def _unsubscribe_serializer():
    return URLSafeSerializer(current_app.config["SECRET_KEY"], salt="berhenti-email")


def make_unsubscribe_token(user_id):
    return _unsubscribe_serializer().dumps(user_id)


def read_unsubscribe_token(token):
    """Mengembalikan id pengguna, atau None kalau tokennya palsu atau rusak."""
    try:
        return int(_unsubscribe_serializer().loads(token))
    except (BadSignature, TypeError, ValueError):
        return None


# ---------- Menyusun isi email ----------

@dataclass
class Digest:
    user: dict
    notifications: list = field(default_factory=list)
    extra_notifications: int = 0   # notifikasi lebih dari MAX_ITEMS
    chats: list = field(default_factory=list)  # [{"name", "count", "conversation_id"}]

    @property
    def is_empty(self):
        return not self.notifications and not self.chats


def describe(n):
    """Kalimat satu notifikasi, sama dengan yang tampil di halaman Notifikasi."""
    who = "Seseorang (anonim)" if n["is_anonymous"] or not n["actor_name"] else n["actor_name"]
    title = n["subject"]
    if n["kind"] == "balasan_thread":
        return f"{who} membalas thread-mu “{title}”."
    if n["kind"] == "balasan_komentar":
        return f"{who} membalas komentarmu di “{title}”."
    if n["kind"] == "verifikasi_diterima":
        return f"Pengalamanmu sebagai {title} di {n['detail']} sudah terverifikasi."
    if n["kind"] == "verifikasi_ditolak":
        return f"Bukti pengalamanmu sebagai {title} di {n['detail']} ditolak. Unggah bukti lain supaya bisa diperiksa lagi."
    if n["kind"] == "perusahaan_disetujui":
        return f"{title}, perusahaan yang kamu tambahkan, sudah disetujui."
    if n["kind"] == "konten_disembunyikan":
        what = "Balasanmu di" if n["detail"] == "balasan" else "Thread-mu"
        return f"{what} “{title}” disembunyikan moderator karena melanggar aturan forum."
    return title


def collect(user, until):
    """Kumpulkan hal baru untuk satu pengguna, dari email terakhirnya sampai `until`."""
    since = user["email_notified_at"] or "1970-01-01 00:00:00"
    placeholders = ", ".join("?" for _ in EMAIL_KINDS)
    rows = query(
        f"""SELECT n.*, u.full_name AS actor_name
              FROM notifications n LEFT JOIN users u ON u.id = n.actor_id
             WHERE n.user_id = ? AND n.is_read = 0 AND n.kind IN ({placeholders})
               AND n.updated_at > ? AND n.updated_at <= ?
             ORDER BY n.updated_at DESC, n.id DESC""",
        (user["id"], *EMAIL_KINDS, since, until),
    )
    # Chat: pesan baru yang belum dibaca, digabung per pengirim. Pengirim yang diblokir dilewati.
    chats = query(
        """SELECT m.conversation_id, s.full_name AS name, COUNT(*) AS count
             FROM messages m
             JOIN conversations c ON c.id = m.conversation_id
             JOIN users s ON s.id = m.sender_id
            WHERE (c.user_low = :me OR c.user_high = :me) AND m.sender_id != :me
              AND m.read_at IS NULL AND m.is_hidden = 0 AND m.deleted_at IS NULL
              AND m.created_at > :since AND m.created_at <= :until
              AND NOT EXISTS (SELECT 1 FROM blocks b WHERE b.blocker_id = :me AND b.blocked_id = m.sender_id)
            GROUP BY m.conversation_id, m.sender_id
            ORDER BY MAX(m.created_at) DESC""",
        {"me": user["id"], "since": since, "until": until},
    )
    return Digest(
        user=user,
        notifications=list(rows[:MAX_ITEMS]),
        extra_notifications=max(0, len(rows) - MAX_ITEMS),
        chats=[dict(row) for row in chats],
    )


def compose(digest):
    """Subjek dan isi email (teks biasa). Dipanggil di dalam test_request_context supaya
    url_for(..., _external=True) menghasilkan alamat lengkap dengan SITE_URL."""
    first_name = digest.user["full_name"].split(" ")[0]
    parts = []
    n_chat = sum(chat["count"] for chat in digest.chats)
    n_notif = len(digest.notifications) + digest.extra_notifications
    if n_chat:
        parts.append(f"{n_chat} pesan baru")
    if n_notif:
        parts.append(f"{n_notif} notifikasi baru")
    subject = "JejakPacil: " + " dan ".join(parts)

    lines = [f"Halo {first_name},", "", "Ada yang baru untukmu di JejakPacil sejak email terakhir.", ""]
    if digest.chats:
        lines.append("PESAN BARU")
        for chat in digest.chats:
            link = url_for("messages.conversation", conversation_id=chat["conversation_id"], _external=True)
            lines.append(f"- {chat['name']} mengirim {chat['count']} pesan: {link}")
        lines.append("")
    if digest.notifications:
        lines.append("NOTIFIKASI")
        for n in digest.notifications:
            link = url_for("notifications.open_one", notification_id=n["id"], _external=True)
            lines.append(f"- {describe(n)}")
            lines.append(f"  {link}")
        if digest.extra_notifications:
            lines.append(f"- Dan {digest.extra_notifications} notifikasi lainnya: "
                         + url_for("notifications.index", _external=True))
        lines.append("")
    lines += [
        "Sampai jumpa,",
        "JejakPacil",
        "",
        "--",
        "Kamu menerima email ini karena notifikasi email menyala di akunmu.",
        "Matikan kapan saja lewat Edit profil, atau buka tautan ini:",
        url_for("notifications.unsubscribe", token=make_unsubscribe_token(digest.user["id"]), _external=True),
    ]
    return subject, "\n".join(lines)


def run(dry_run=False, echo=print):
    """Kirim semua ringkasan yang perlu dikirim. Mengembalikan (terkirim, gagal)."""
    # Batas atas dibuat 1 detik sebelum sekarang. Waktu di SQLite hanya sampai detik, jadi hal
    # yang masuk pada detik yang sama dengan perintah ini bisa terlewat; dengan batas ini ia
    # pasti ikut di email berikutnya (yang mengambil semua yang lebih baru dari `until`).
    until = query("SELECT datetime('now', '-1 second') AS until", one=True)["until"]
    users = query(
        "SELECT * FROM users WHERE is_verified = 1 AND email_notifications = 1 ORDER BY id"
    )
    site = current_app.config["SITE_URL"]
    sent = failed = 0
    for user in users:
        digest = collect(user, until)
        if digest.is_empty:
            continue
        with current_app.test_request_context(base_url=site):
            subject, body = compose(digest)
        if dry_run:
            echo(f"=== Untuk: {user['email']}\nSubjek: {subject}\n\n{body}\n")
            sent += 1
            continue
        if send_mail(user["email"], subject, body):
            # Hanya dicatat kalau benar-benar terkirim; kalau gagal, dicoba lagi di putaran berikutnya.
            execute("UPDATE users SET email_notified_at = ? WHERE id = ?", (until, user["id"]))
            sent += 1
        else:
            failed += 1
    return sent, failed
