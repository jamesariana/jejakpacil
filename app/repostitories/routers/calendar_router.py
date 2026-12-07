# app/routers/calendar_router.py
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.schemas.internship_calendar import (
    AnnualCalendarResponse,
    CompanyCalendarBadgeOut,
    OpenThisMonthResponse,
    RecruitmentPatternCreate,
    RecruitmentPatternOut,
)
from app.services.calendar_service import RecruitmentCalendarService

router = APIRouter(prefix="/api/recruitment-calendar", tags=["Recruitment Calendar"])


# Dependency placeholder: hubungkan ke container/DI proyek JejakPacil
def get_calendar_service() -> RecruitmentCalendarService:
    raise NotImplementedError("Sambungkan dengan implementasi RecruitmentCalendarRepository")


@router.get("/open-this-month", response_model=OpenThisMonthResponse)
def list_open_this_month(
    month: int | None = Query(default=None, ge=1, le=12, description="Override bulan (1-12) untuk filter/testing"),
    q: str | None = Query(default=None, max_length=100, description="Cari nama perusahaan atau program"),
    category: str | None = Query(default=None, max_length=80, description="Filter kategori/posisi"),
    service: RecruitmentCalendarService = Depends(get_calendar_service),
) -> OpenThisMonthResponse:
    try:
        return service.get_open_this_month(month=month, query=q, category=category)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/annual", response_model=AnnualCalendarResponse)
def get_annual_calendar(
    q: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, max_length=80),
    highlight_month: int | None = Query(default=None, ge=1, le=12),
    service: RecruitmentCalendarService = Depends(get_calendar_service),
) -> AnnualCalendarResponse:
    return service.get_annual_calendar(
        query=q, category=category, highlight_month=highlight_month
    )


@router.get("/companies/{company_id}", response_model=CompanyCalendarBadgeOut)
def get_company_recruitment_badge(
    company_id: int,
    service: RecruitmentCalendarService = Depends(get_calendar_service),
) -> CompanyCalendarBadgeOut:
    return service.get_company_badge_summary(company_id=company_id)


@router.post("/patterns", response_model=RecruitmentPatternOut, status_code=status.HTTP_201_CREATED)
def create_recruitment_pattern(
    payload: RecruitmentPatternCreate,
    service: RecruitmentCalendarService = Depends(get_calendar_service),
    # Tambahkan dependency admin/curator auth sesuai sistem JejakPacil
) -> RecruitmentPatternOut:
    return service.create_pattern(payload)