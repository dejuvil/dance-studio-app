from datetime import date, datetime

from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models import Booking, User, WeeklySchedule


router = APIRouter()


def get_current_user(request: Request, db: Session):
    """
    Получает текущего авторизованного пользователя.
    """

    user_id = request.session.get("user_id")

    if not user_id:
        return None

    user = db.query(User).filter(
        User.id == user_id,
        User.is_active == True
    ).first()

    return user


@router.post("/bookings/create")
def create_booking(
    request: Request,
    slot_id: int = Form(...),
    lesson_date: date = Form(...),
    db: Session = Depends(get_db)
):
    """
    Создаёт запись клиента на конкретное занятие.
    """

    user = get_current_user(request, db)

    if user is None:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    if user.role != "client":
        return RedirectResponse(
            url="/",
            status_code=303
        )

    slot = db.query(WeeklySchedule).filter(
        WeeklySchedule.id == slot_id
    ).first()

    if slot is None:
        return RedirectResponse(
            url="/?booking_error=not_found#schedule",
            status_code=303
        )

    # Проверяем соответствие даты дню недели расписания.
    if lesson_date.weekday() != slot.day_of_week:
        return RedirectResponse(
            url="/?booking_error=invalid_date#schedule",
            status_code=303
        )

    # Нельзя записаться на уже начавшееся занятие.
    lesson_start = datetime.strptime(
        slot.start_time,
        "%H:%M"
    ).time()

    lesson_datetime = datetime.combine(
        lesson_date,
        lesson_start
    )

    if lesson_datetime <= datetime.now():
        return RedirectResponse(
            url="/?booking_error=past_lesson#schedule",
            status_code=303
        )

    # Проверяем, нет ли уже активной записи.
    existing_booking = db.query(Booking).filter(
        Booking.user_id == user.id,
        Booking.weekly_schedule_id == slot.id,
        Booking.lesson_date == lesson_date,
        Booking.status == "active"
    ).first()

    if existing_booking:
        return RedirectResponse(
            url="/?booking_error=already_booked#schedule",
            status_code=303
        )

    booking = Booking(
        user_id=user.id,
        weekly_schedule_id=slot.id,
        lesson_date=lesson_date,
        status="active"
    )

    db.add(booking)
    db.commit()

    return RedirectResponse(
        url="/profile?booking=success",
        status_code=303
    )


@router.post("/bookings/cancel/{booking_id}")
def cancel_booking(
    booking_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Отменяет активную запись клиента.
    """

    user = get_current_user(request, db)

    if user is None:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    if user.role != "client":
        return RedirectResponse(
            url="/",
            status_code=303
        )

    booking = db.query(Booking).options(
        joinedload(Booking.weekly_schedule)
    ).filter(
        Booking.id == booking_id,
        Booking.user_id == user.id,
        Booking.status == "active"
    ).first()

    if booking is None:
        return RedirectResponse(
            url="/profile?booking_error=not_found",
            status_code=303
        )

    lesson_start = datetime.strptime(
        booking.weekly_schedule.start_time,
        "%H:%M"
    ).time()

    lesson_datetime = datetime.combine(
        booking.lesson_date,
        lesson_start
    )

    # Отменить можно только до начала занятия.
    if datetime.now() >= lesson_datetime:
        return RedirectResponse(
            url="/profile?booking_error=too_late",
            status_code=303
        )

    booking.status = "cancelled"
    booking.cancelled_at = datetime.utcnow()

    db.commit()

    return RedirectResponse(
        url="/profile?booking=cancelled",
        status_code=303
    )