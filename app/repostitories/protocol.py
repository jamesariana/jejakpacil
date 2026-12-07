# app/repositories/protocols.py
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, Sequence


@dataclass(frozen=True, slots=True)
class PatternRecord:
    id: int
    company_id: int
    company_name: str
    company_slug: str | None
    company_category: str | None
    program_name: str
    category: str
    typical_months: list[int]
    window_note: str | None
    source_note: str | None
    is_active: bool


@dataclass(frozen=True, slots=True)
class NotificationRecord:
    id: int
    user_id: int
    company_id: int
    company_name: str | None
    type: str
    target_id: int
    message: str
    is_read: bool
    created_at: datetime


class RecruitmentCalendarRepository(Protocol):
    def list_patterns(
        self,
        *,
        company_id: int | None = None,
        query: str | None = None,
        category: str | None = None,
        only_active: bool = True,
    ) -> Sequence[PatternRecord]: ...

    def create_pattern(
        self,
        *,
        company_id: int,
        program_name: str,
        category: str,
        typical_months: list[int],
        window_note: str | None,
        source_note: str | None,
        is_active: bool,
    ) -> PatternRecord: ...


class CompanyFollowRepository(Protocol):
    def is_following(self, *, user_id: int, company_id: int) -> bool: ...
    def count_followers(self, *, company_id: int) -> int: ...
    def follow(self, *, user_id: int, company_id: int) -> bool:
        """Return True jika baru dibuat, False jika sudah follow sebelumnya."""
        ...
    def unfollow(self, *, user_id: int, company_id: int) -> bool:
        """Return True jika dihapus, False jika memang belum follow."""
        ...
    def list_follower_ids(self, *, company_id: int) -> Sequence[int]: ...
    def get_company_name(self, *, company_id: int) -> str | None: ...


class NotificationRepository(Protocol):
    def bulk_create(
        self,
        *,
        user_ids: Sequence[int],
        company_id: int,
        activity_type: str,
        target_id: int,
        message: str,
    ) -> int: ...

    def list_for_user(
        self,
        *,
        user_id: int,
        unread_only: bool = False,
        limit: int = 20,
        offset: int = 0,
    ) -> Sequence[NotificationRecord]: ...

    def count_unread(self, *, user_id: int) -> int: ...

    def mark_read(self, *, user_id: int, notification_id: int) -> int: ...

    def mark_all_read(self, *, user_id: int) -> int: ...