# app/routers/follow_router.py
from __future__ import annotations

from dataclasses import dataclass

from fastapi import APIRouter, Depends, Query

from app.schemas.company_follow import FollowStatusOut, MarkReadOut, NotificationListOut
from app.services.follow_notification_service import (
    CompanyFollowService,
    NotificationService,
)


@dataclass
class AuthenticatedUser:
    id: int


def get_current_user() -> AuthenticatedUser:
    raise NotImplementedError("Sambungkan dengan auth middleware/JWT/session JejakPacil")


def get_optional_user() -> AuthenticatedUser | None:
    return None


def get_follow_service() -> CompanyFollowService:
    raise NotImplementedError("Sambungkan dengan CompanyFollowRepository")


def get_notification_service() -> NotificationService:
    raise NotImplementedError("Sambungkan dengan NotificationRepository")


router = APIRouter(prefix="/api", tags=["Follow & Notifications"])


@router.get("/companies/{company_id}/follow", response_model=FollowStatusOut)
def get_company_follow_status(
    company_id: int,
    user: AuthenticatedUser | None = Depends(get_optional_user),
    service: CompanyFollowService = Depends(get_follow_service),
) -> FollowStatusOut:
    return service.get_status(
        user_id=user.id if user else None,
        company_id=company_id,
    )


@router.post("/companies/{company_id}/follow/toggle", response_model=FollowStatusOut)
def toggle_company_follow(
    company_id: int,
    user: AuthenticatedUser = Depends(get_current_user),
    service: CompanyFollowService = Depends(get_follow_service),
) -> FollowStatusOut:
    return service.toggle_follow(user_id=user.id, company_id=company_id)


@router.get("/notifications", response_model=NotificationListOut)
def list_my_notifications(
    unread_only: bool = Query(default=False),
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    user: AuthenticatedUser = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> NotificationListOut:
    return service.list_notifications(
        user_id=user.id,
        unread_only=unread_only,
        limit=limit,
        offset=offset,
    )


@router.get("/notifications/unread-count")
def get_unread_count(
    user: AuthenticatedUser = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> dict[str, int]:
    result = service.list_notifications(user_id=user.id, unread_only=True, limit=1)
    return {"unread_count": result.unread_count}


@router.post("/notifications/{notification_id}/read", response_model=MarkReadOut)
def mark_one_notification_read(
    notification_id: int,
    user: AuthenticatedUser = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> MarkReadOut:
    return service.mark_notification_read(
        user_id=user.id,
        notification_id=notification_id,
    )


@router.post("/notifications/read-all", response_model=MarkReadOut)
def mark_all_notifications_read(
    user: AuthenticatedUser = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> MarkReadOut:
    return service.mark_all_read(user_id=user.id)