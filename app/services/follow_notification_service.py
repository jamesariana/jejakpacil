# app/services/follow_notification_service.py
from __future__ import annotations

from app.repositories.protocols import CompanyFollowRepository, NotificationRepository

from app.schemas.company_follow import (
    ActivityType,
    FollowStatusOut,
    MarkReadOut,
    NotificationListOut,
    NotificationOut,
)

ACTIVITY_LABELS_ID: dict[ActivityType, str] = {
    ActivityType.EXPERIENCE: "pengalaman magang baru",
    ActivityType.SELECTION_STORY: "cerita seleksi baru",
    ActivityType.DISCUSSION: "diskusi baru",
}


class CompanyFollowService:
    """Mengelola aksi follow/unfollow dan status pengikut perusahaan."""

    def __init__(self, follow_repo: CompanyFollowRepository) -> None:
        self._repo = follow_repo

    def get_status(self, *, user_id: int | None, company_id: int) -> FollowStatusOut:
        is_following = (
            self._repo.is_following(user_id=user_id, company_id=company_id)
            if user_id is not None
            else False
        )
        follower_count = self._repo.count_followers(company_id=company_id)
        return FollowStatusOut(
            company_id=company_id,
            is_following=is_following,
            follower_count=follower_count,
        )

    def toggle_follow(self, *, user_id: int, company_id: int) -> FollowStatusOut:
        if self._repo.is_following(user_id=user_id, company_id=company_id):
            self._repo.unfollow(user_id=user_id, company_id=company_id)
            now_following = False
        else:
            self._repo.follow(user_id=user_id, company_id=company_id)
            now_following = True

        follower_count = self._repo.count_followers(company_id=company_id)
        return FollowStatusOut(
            company_id=company_id,
            is_following=now_following,
            follower_count=follower_count,
        )


class NotificationService:
    """Mengelola pembuatan (trigger) dan pembacaan notifikasi."""

    def __init__(
        self,
        follow_repo: CompanyFollowRepository,
        notif_repo: NotificationRepository,
    ) -> None:
        self._follow_repo = follow_repo
        self._notif_repo = notif_repo

    def notify_company_followers(
        self,
        *,
        company_id: int,
        actor_user_id: int,
        activity_type: ActivityType,
        target_id: int,
        title_preview: str | None = None,
    ) -> int:
        """
        Dipanggil oleh service/hook/background task setelah pengalaman, cerita seleksi,
        atau diskusi baru berhasil disimpan.
        Mengembalikan jumlah notifikasi yang dibuat.
        """
        follower_ids = self._follow_repo.list_follower_ids(company_id=company_id)
        # Jangan pernah mengirim notifikasi ke pembuat konten itu sendiri
        recipient_ids = sorted(
            {uid for uid in follower_ids if uid != actor_user_id}
        )
        if not recipient_ids:
            return 0

        company_name = self._follow_repo.get_company_name(company_id=company_id) or "Perusahaan"
        activity_label = ACTIVITY_LABELS_ID[activity_type]

        if title_preview and title_preview.strip():
            clean_preview = title_preview.strip()[:100]
            message = f"{company_name} memiliki {activity_label}: \"{clean_preview}\""
        else:
            message = f"{company_name} memiliki {activity_label}."

        return self._notif_repo.bulk_create(
            user_ids=recipient_ids,
            company_id=company_id,
            activity_type=activity_type.value,
            target_id=target_id,
            message=message[:300],
        )

    def list_notifications(
        self,
        *,
        user_id: int,
        unread_only: bool = False,
        limit: int = 20,
        offset: int = 0,
    ) -> NotificationListOut:
        safe_limit = max(1, min(limit, 50))
        safe_offset = max(0, offset)

        records = self._notif_repo.list_for_user(
            user_id=user_id,
            unread_only=unread_only,
            limit=safe_limit,
            offset=safe_offset,
        )
        unread_count = self._notif_repo.count_unread(user_id=user_id)

        items = [
            NotificationOut(
                id=r.id,
                user_id=r.user_id,
                company_id=r.company_id,
                company_name=r.company_name,
                type=ActivityType(r.type),
                target_id=r.target_id,
                message=r.message,
                is_read=r.is_read,
                created_at=r.created_at,
            )
            for r in records
        ]
        return NotificationListOut(unread_count=unread_count, items=items)

    def mark_notification_read(self, *, user_id: int, notification_id: int) -> MarkReadOut:
        # Repository wajib memfilter `user_id == current_user.id` untuk mencegah IDOR
        updated = self._notif_repo.mark_read(
            user_id=user_id, notification_id=notification_id
        )
        unread = self._notif_repo.count_unread(user_id=user_id)
        return MarkReadOut(updated_count=updated, unread_count=unread)

    def mark_all_read(self, *, user_id: int) -> MarkReadOut:
        updated = self._notif_repo.mark_all_read(user_id=user_id)
        unread = self._notif_repo.count_unread(user_id=user_id)
        return MarkReadOut(updated_count=updated, unread_count=unread)