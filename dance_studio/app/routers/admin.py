
from datetime import date

from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import joinedload

from app.database.database import SessionLocal
from app.models.user import User
from app.models.booking import Booking
from app.models.lesson import LessonType, WeeklySchedule
from app.services.auth_service import hash_password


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



@router.get("/bookings")
async def admin_bookings(request: Request):
    db = SessionLocal()

    try:
        admin = get_admin(request, db)

        if admin is None:
            return RedirectResponse(
                url="/login",
                status_code=303
            )

        selected_date = request.query_params.get("date")

        if selected_date:
            try:
                selected_date = date.fromisoformat(selected_date)
            except ValueError:
                selected_date = date.today()
        else:
            selected_date = date.today()

        lessons = (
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

        selected_slot_id = request.query_params.get("slot_id")

        bookings = []

        if selected_slot_id:
            try:
                selected_slot_id = int(selected_slot_id)
            except ValueError:
                selected_slot_id = None

        if selected_slot_id:
            bookings = (
                db.query(Booking)
                .options(
                    joinedload(Booking.user),
                    joinedload(Booking.weekly_schedule).joinedload(
                        WeeklySchedule.lesson_type
                    ),
                    joinedload(Booking.weekly_schedule).joinedload(
                        WeeklySchedule.studio
                    )
                )
                .filter(
                    Booking.weekly_schedule_id == selected_slot_id,
                    Booking.lesson_date == selected_date,
                    Booking.status == "active"
                )
                .order_by(Booking.created_at)
                .all()
            )
        return templates.TemplateResponse(
            request=request,
            name="admin/bookings.html",
            context={
                "user": admin,
                "lessons": lessons,
                "bookings": bookings,
                "selected_date": selected_date
            }
        )

    finally:
        db.close()


@router.get("/clients")
async def admin_clients(request: Request):
    db = SessionLocal()

    try:
        admin = get_admin(request, db)

        if admin is None:
            return RedirectResponse(
                url="/login",
                status_code=303
            )

        clients = (
            db.query(User)
            .filter(User.role == "client")
            .order_by(User.full_name, User.username)
            .all()
        )

        return templates.TemplateResponse(
            request=request,
            name="admin/clients.html",
            context={
                "user": admin,
                "clients": clients
            }
        )

    finally:
        db.close()



@router.get("/clients/create")
async def admin_client_create_page(request: Request):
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
            name="admin/client_create.html",
            context={
                "user": admin,
                "error": None
            }
        )

    finally:
        db.close()


@router.post("/clients/create")
async def admin_client_create(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    email: str = Form(""),
    phone: str = Form("")
):
    db = SessionLocal()

    try:
        admin = get_admin(request, db)

        if admin is None:
            return RedirectResponse(
                url="/login",
                status_code=303
            )

        username = username.strip()
        full_name = full_name.strip()
        email = email.strip() or None
        phone = phone.strip() or None

        if not username or not password or not full_name:
            return templates.TemplateResponse(
                request=request,
                name="admin/client_create.html",
                context={
                    "user": admin,
                    "error": "Заполните все обязательные поля."
                },
                status_code=400
            )

        existing_user = db.query(User).filter(
            User.username == username
        ).first()

        if existing_user:
            return templates.TemplateResponse(
                request=request,
                name="admin/client_create.html",
                context={
                    "user": admin,
                    "error": "Пользователь с таким логином уже существует."
                },
                status_code=400
            )

        name_parts = full_name.split(maxsplit=1)

        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        client = User(
            username=username,
            password_hash=hash_password(password),
            role="client",
            first_name=first_name,
            last_name=last_name,
            full_name=full_name,
            email=email or "",
            phone=phone,
            is_active=True
        )

        db.add(client)
        db.commit()
        db.refresh(client)

        return RedirectResponse(
            url=f"/admin/clients/{client.id}",
            status_code=303
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


@router.get("/clients/{client_id}")
async def admin_client_detail(client_id: int, request: Request):
    db = SessionLocal()

    try:
        admin = get_admin(request, db)

        if admin is None:
            return RedirectResponse(
                url="/login",
                status_code=303
            )

        client = db.query(User).filter(
            User.id == client_id,
            User.role == "client"
        ).first()

        if client is None:
            return RedirectResponse(
                url="/admin/clients",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="admin/client_detail.html",
            context={
                "user": admin,
                "client": client
            }
        )

    finally:
        db.close()


