
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class LessonType(Base):
    """
    Каталог танцевальных направлений.
    Здесь хранятся сами занятия, независимо от даты.
    """

    __tablename__ = "lesson_types"

    id = Column(Integer, primary_key=True, index=True)

    slug = Column(String(100), unique=True, nullable=False)
    name = Column(String(150), nullable=False)

    teacher = Column(String(150), nullable=False)

    level = Column(String(100), nullable=False)

    description = Column(Text, nullable=False)

    duration_minutes = Column(Integer, default=90)

    weekly_slots = relationship(
        "WeeklySchedule",
        back_populates="lesson_type"
    )


class Studio(Base):
    """
    Список студий.
    """

    __tablename__ = "studios"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    address = Column(String(255), nullable=False)

    weekly_slots = relationship(
        "WeeklySchedule",
        back_populates="studio"
    )


class WeeklySchedule(Base):
    """
    Повторяющееся расписание по дням недели.

    day_of_week:
    0 — понедельник
    1 — вторник
    2 — среда
    3 — четверг
    4 — пятница
    5 — суббота
    6 — воскресенье
    """

    __tablename__ = "weekly_schedule"

    __table_args__ = (
        UniqueConstraint(
            "day_of_week",
            "start_time",
            name="unique_weekday_time"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    day_of_week = Column(Integer, nullable=False, index=True)

    start_time = Column(String(5), nullable=False)

    end_time = Column(String(5), nullable=False)

    lesson_type_id = Column(
        Integer,
        ForeignKey("lesson_types.id"),
        nullable=False
    )

    studio_id = Column(
        Integer,
        ForeignKey("studios.id"),
        nullable=False
    )

    lesson_type = relationship(
        "LessonType",
        back_populates="weekly_slots"
    )

    studio = relationship(
        "Studio",
        back_populates="weekly_slots"
    )
