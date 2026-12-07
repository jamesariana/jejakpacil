# app/schemas/company_follow.py
from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from pydantic import BaseModel, Field


class ActivityType(StrEnum):
    EXPERIENCE = "experience"
    SELECTION_STORY = "selection_story"
    DISCUSSION = "discussion"


class FollowStatusOut(BaseModel):
    company_id: int
    is_following: bool
    follower_count: int


class NotificationOut(BaseModel):
    id: int
    user_id: int
    company_id: int
    company_name: str | None = None
    type: ActivityType
    target_id: int
    message: str
    is_read: bool
    created_at: datetime


class NotificationListOut(BaseModel):
    unread_count: int
    items: list[NotificationOut]


class MarkReadOut(BaseModel):
    updated_count: int
    unread_count: int