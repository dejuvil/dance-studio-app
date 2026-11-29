
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.user import User
from app.services.auth_service import verify_password


router = APIRouter()


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == username
    ).first()

    if user is None or not user.is_active:
        return RedirectResponse(
            url="/login?error=1",
            status_code=303
        )

    if not verify_password(password, user.password_hash):
        return RedirectResponse(
            url="/login?error=1",
            status_code=303
        )

    request.session["user_id"] = user.id
    request.session["username"] = user.username
    request.session["role"] = user.role

    if user.role == "admin":
        return RedirectResponse(
            url="/admin",
            status_code=303
        )

    return RedirectResponse(
        url="/profile",
        status_code=303
    )


@router.get("/logout")
def logout(request: Request):
    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303
    )
