
from datetime import date

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import joinedload

from app.database.database import SessionLocal
from app.models.user import User
from app.models.booking import Booking
from app.models.lesson import LessonType, WeeklySchedule


router = APIRouter(
    prefix="/admin",
    tags=["admin"]
)

templates = Jinja2Templates(directory="app/templates")


def get_admin(request: Request, db):
    """Проверяет, что пользователь является администратором."""

    user_id = request.session.get("user_id")

    if not user_id:
        return None

    user = db.query(User).filter(
        User.id == user_id,
        User.is_active == True
    ).first()

    if user is None or user.role != "admin":
        return None

    return user


@router.get("")
async def admin_dashboard(request: Request):
    db = SessionLocal()

    try:
        admin = get_admin(request, db)

        if admin is None:
            return RedirectResponse(
                url="/login",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="admin/dashboard.html",
            context={
                "user": admin
            }
        )

    finally:
        db.close()
