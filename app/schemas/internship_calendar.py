# app/schemas/internship_calendar.py
from __future__ import annotations

from datetime import datetime
from typing import Annotated
from pydantic import BaseModel, Field, field_validator


MonthInt = Annotated[int, Field(ge=1, le=12)]

MONTH_NAMES_ID: dict[int, str] = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}


class RecruitmentPatternCreate(BaseModel):
    """Input untuk menambah/memperbarui pola rekrutmen magang perusahaan."""

    company_id: int
    program_name: str = Field(min_length=2, max_length=150)
    category: str = Field(
        default="Software Engineering",
        max_length=80,
        description="Misal: Software Engineering, Data, Product, UI/UX",
    )
    typical_months: list[MonthInt] = Field(min_length=1, max_length=12)
    window_note: str | None = Field(
        default=None,
        max_length=255,
        description="Catatan periode, misal: 'Awal Februari - Pertengahan Maret'",
    )
    source_note: str | None = Field(
        default=None,
        max_length=255,
        description="Keterangan sumber historis, misal: 'Data alumni Fasilkom 2023-2025'",
    )
    is_active: bool = True

    @field_validator("typical_months")
    @classmethod
    def normalize_months(cls, value: list[int]) -> list[int]:
        # Pastikan unik dan terurut dari Januari -> Desember
        return sorted(set(value))


class RecruitmentPatternOut(BaseModel):
    id: int
    company_id: int
    company_name: str
    company_slug: str | None = None
    company_category: str | None = None
    program_name: str
    category: str
    typical_months: list[int]
    typical_month_labels: list[str]
    summary_text: str
    window_note: str | None = None
    source_note: str | None = None
    is_open_this_month: bool = False


class CalendarMonthBucket(BaseModel):
    month: int
    month_name: str
    is_current_month: bool
    program_count: int
    programs: list[RecruitmentPatternOut]


class OpenThisMonthResponse(BaseModel):
    active_month: int
    active_month_name: str
    query: str | None = None
    category: str | None = None
    total_programs: int
    items: list[RecruitmentPatternOut]


class AnnualCalendarResponse(BaseModel):
    year_reference: int
    active_month: int
    months: list[CalendarMonthBucket]


class CompanyCalendarBadgeOut(BaseModel):
    """Ringkasan kalender & badge untuk halaman detail perusahaan."""

    company_id: int
    active_month: int
    typical_months: list[int]
    badge_text: str
    is_usually_open_now: bool
    programs: list[RecruitmentPatternOut]