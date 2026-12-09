# app/services/calendar_service.py
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from app.repositories.protocols import PatternRecord, RecruitmentCalendarRepository

from app.schemas.internship_calendar import (
    MONTH_NAMES_ID,
    AnnualCalendarResponse,
    CalendarMonthBucket,
    CompanyCalendarBadgeOut,
    OpenThisMonthResponse,
    RecruitmentPatternCreate,
    RecruitmentPatternOut,
)

JAKARTA_TZ = ZoneInfo("Asia/Jakarta")


def get_current_jakarta_month(now: datetime | None = None) -> int:
    """Mengembalikan bulan aktif (1-12) berdasarkan waktu Asia/Jakarta."""
    ref = now.astimezone(JAKARTA_TZ) if now else datetime.now(JAKARTA_TZ)
    return ref.month


def format_month_list_id(months: list[int]) -> str:
    """Contoh: [2, 8] -> 'Februari dan Agustus'; [1, 5, 9] -> 'Januari, Mei, dan September'."""
    labels = [MONTH_NAMES_ID[m] for m in sorted(set(months)) if m in MONTH_NAMES_ID]
    if not labels:
        return "Belum ada jadwal historis"
    if len(labels) == 1:
        return labels[0]
    if len(labels) == 2:
        return f"{labels[0]} dan {labels[1]}"
    return f"{', '.join(labels[:-1])}, dan {labels[-1]}"


class RecruitmentCalendarService:
    """Service untuk kalender rekrutmen 12 bulan dan filter 'Yang Biasanya Buka Bulan Ini'."""

    def __init__(self, repo: RecruitmentCalendarRepository) -> None:
        self._repo = repo

    def _to_out(self, rec: PatternRecord, active_month: int) -> RecruitmentPatternOut:
        months = sorted(set(rec.typical_months))
        labels = [MONTH_NAMES_ID[m] for m in months if m in MONTH_NAMES_ID]
        summary = f"{rec.company_name} ({rec.program_name}) biasanya buka {format_month_list_id(months)}"
        return RecruitmentPatternOut(
            id=rec.id,
            company_id=rec.company_id,
            company_name=rec.company_name,
            company_slug=rec.company_slug,
            company_category=rec.company_category,
            program_name=rec.program_name,
            category=rec.category,
            typical_months=months,
            typical_month_labels=labels,
            summary_text=summary,
            window_note=rec.window_note,
            source_note=rec.source_note,
            is_open_this_month=active_month in months,
        )

    def create_pattern(self, payload: RecruitmentPatternCreate) -> RecruitmentPatternOut:
        record = self._repo.create_pattern(
            company_id=payload.company_id,
            program_name=payload.program_name.strip(),
            category=payload.category.strip(),
            typical_months=payload.typical_months,
            window_note=payload.window_note.strip() if payload.window_note else None,
            source_note=payload.source_note.strip() if payload.source_note else None,
            is_active=payload.is_active,
        )
        return self._to_out(record, get_current_jakarta_month())

    def get_open_this_month(
        self,
        *,
        month: int | None = None,
        query: str | None = None,
        category: str | None = None,
    ) -> OpenThisMonthResponse:
        active_month = month if month is not None else get_current_jakarta_month()
        if not 1 <= active_month <= 12:
            raise ValueError("Parameter bulan harus berada di antara 1 dan 12.")

        normalized_q = query.strip() if query and query.strip() else None
        normalized_cat = category.strip() if category and category.strip() else None

        records = self._repo.list_patterns(
            query=normalized_q,
            category=normalized_cat,
            only_active=True,
        )

        # Filter di Python menjamin portabilitas lintas SQLite/PostgreSQL/MySQL
        matched = [
            self._to_out(rec, active_month)
            for rec in records
            if active_month in rec.typical_months
        ]
        matched.sort(key=lambda item: (item.company_name.lower(), item.program_name.lower()))

        return OpenThisMonthResponse(
            active_month=active_month,
            active_month_name=MONTH_NAMES_ID[active_month],
            query=normalized_q,
            category=normalized_cat,
            total_programs=len(matched),
            items=matched,
        )

    def get_annual_calendar(
        self,
        *,
        query: str | None = None,
        category: str | None = None,
        highlight_month: int | None = None,
    ) -> AnnualCalendarResponse:
        now = datetime.now(JAKARTA_TZ)
        active_month = highlight_month or now.month
        records = self._repo.list_patterns(
            query=query.strip() if query and query.strip() else None,
            category=category.strip() if category and category.strip() else None,
            only_active=True,
        )

        buckets: dict[int, list[RecruitmentPatternOut]] = {m: [] for m in range(1, 13)}
        for rec in records:
            out = self._to_out(rec, active_month)
            for m in out.typical_months:
                if m in buckets:
                    buckets[m].append(out)

        months_out = []
        for m in range(1, 13):
            programs = sorted(
                buckets[m], key=lambda item: (item.company_name.lower(), item.program_name.lower())
            )
            months_out.append(
                CalendarMonthBucket(
                    month=m,
                    month_name=MONTH_NAMES_ID[m],
                    is_current_month=(m == active_month),
                    program_count=len(programs),
                    programs=programs,
                )
            )

        return AnnualCalendarResponse(
            year_reference=now.year,
            active_month=active_month,
            months=months_out,
        )

    def get_company_badge_summary(self, *, company_id: int) -> CompanyCalendarBadgeOut:
        active_month = get_current_jakarta_month()
        records = self._repo.list_patterns(company_id=company_id, only_active=True)
        programs = [self._to_out(rec, active_month) for rec in records]

        all_months = sorted({m for p in programs for m in p.typical_months})
        is_open_now = active_month in all_months

        if not all_months:
            badge_text = "Belum ada data pola bulan rekrutmen"
        elif is_open_now:
            badge_text = f"Biasanya buka bulan ini ({MONTH_NAMES_ID[active_month]}) • Pola: {format_month_list_id(all_months)}"
        else:
            badge_text = f"Biasanya buka: {format_month_list_id(all_months)}"

        return CompanyCalendarBadgeOut(
            company_id=company_id,
            active_month=active_month,
            typical_months=all_months,
            badge_text=badge_text,
            is_usually_open_now=is_open_now,
            programs=programs,
        )