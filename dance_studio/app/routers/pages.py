
from datetime import date, timedelta

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import joinedload

from app.database.database import SessionLocal
from app.models.lesson import LessonType, WeeklySchedule
from app.models.user import User


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


# Границы календаря
CALENDAR_START = date(2026, 11, 1)
CALENDAR_END = date(2027, 1, 31)


def get_current_user(request: Request, db):
    user_id = request.session.get("user_id")

    if not user_id:
        return None

    user = db.query(User).filter(
        User.id == user_id,
        User.is_active == True
    ).first()

    return user


def get_calendar_lessons(db):
    """
    Формирует занятия на все даты календаря
    на основе повторяющегося недельного расписания.
    """

    weekly_entries = (
        db.query(WeeklySchedule)
        .options(
            joinedload(WeeklySchedule.lesson_type),
            joinedload(WeeklySchedule.studio)
        )
        .order_by(
            WeeklySchedule.day_of_week,
            WeeklySchedule.start_time
        )
        .all()
    )

    weekly_map = {}

    for entry in weekly_entries:
        weekly_map.setdefault(
            entry.day_of_week,
            []
        ).append(entry)

    calendar_lessons = []

    current_date = CALENDAR_START

    while current_date <= CALENDAR_END:
        weekday = current_date.weekday()

        entries = weekly_map.get(weekday, [])

        for entry in entries:
            lesson = entry.lesson_type
            studio = entry.studio

            calendar_lessons.append({
                "id": lesson.id,
                "name": lesson.name,
                "teacher": lesson.teacher,
                "level": lesson.level,
                "description": lesson.description,
                "duration": lesson.duration_minutes,
                "date": current_date.isoformat(),
                "time": (
                    f"{entry.start_time} – "
                    f"{entry.end_time}"
                ),
                "start_time": entry.start_time,
                "end_time": entry.end_time,
                "studio": studio.name,
                "studio_address": studio.address
            })

        current_date += timedelta(days=1)

    return calendar_lessons


# Главная страница
@router.get("/")
async def home(request: Request):
    db = SessionLocal()

    try:
        lessons = get_calendar_lessons(db)
        user = get_current_user(request, db)

        return templates.TemplateResponse(
            request=request,
            name="home.html",
            context={
                "lessons": lessons,
                "calendar_start": CALENDAR_START.isoformat(),
                "calendar_end": CALENDAR_END.isoformat(),
                "user": user
            }
        )

    finally:
        db.close()


# Страница входа
@router.get("/login")
async def login_page(request: Request):
    db = SessionLocal()

    try:
        user = get_current_user(request, db)

        if user:
            if user.role == "admin":
                return RedirectResponse(
                    url="/admin",
                    status_code=303
                )

            return RedirectResponse(
                url="/profile",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "error": request.query_params.get("error")
            }
        )

    finally:
        db.close()


# Страница подробной информации о направлении
@router.get("/lessons/{lesson_id}")
async def lesson_detail(
    request: Request,
    lesson_id: int
):
    db = SessionLocal()

    try:
        lesson = db.query(LessonType).filter(
            LessonType.id == lesson_id
        ).first()

        if lesson is None:
            raise HTTPException(
                status_code=404,
                detail="Занятие не найдено"
            )

        user = get_current_user(request, db)

        return templates.TemplateResponse(
            request=request,
            name="lesson_detail.html",
            context={
                "lesson": lesson,
                "user": user
            }
        )

    finally:
        db.close()


# Личный кабинет клиента
@router.get("/profile")
async def profile(request: Request):
    db = SessionLocal()

    try:
        user = get_current_user(request, db)

        if user is None:
            return RedirectResponse(
                url="/login",
                status_code=303
            )

        if user.role == "admin":
            return RedirectResponse(
                url="/admin",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="profile.html",
            context={
                "user": user
            }
        )

    finally:
        db.close()
