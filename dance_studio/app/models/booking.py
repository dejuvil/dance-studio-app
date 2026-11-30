from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    Index,
    text
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Booking(Base):
    """
    Запись клиента на конкретное занятие
    в определённую дату.
    """

    __tablename__ = "bookings"

    __table_args__ = (
        Index(
            "uq_active_booking",
            "user_id",
            "weekly_schedule_id",
            "lesson_date",
            unique=True,
            sqlite_where=text("status = 'active'")
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    weekly_schedule_id = Column(
        Integer,
        ForeignKey("weekly_schedule.id"),
        nullable=False,
        index=True
    )

    lesson_date = Column(
        Date,
        nullable=False,
        index=True
    )

    status = Column(
        String(20),
        nullable=False,
        default="active"
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    cancelled_at = Column(
        DateTime,
        nullable=True
    )

    user = relationship(
        "User",
        backref="bookings"
    )

    weekly_schedule = relationship(
        "WeeklySchedule",
        backref="bookings"
    )