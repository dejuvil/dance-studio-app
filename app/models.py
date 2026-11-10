
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# Функция получения текущего времени с часовым поясом UTC
def get_current_time():
    return datetime.now(timezone.utc)


# ============================================================
# 1. USER — пользователи системы
# ============================================================

class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('guest', 'admin', 'owner')",
            name="check_user_role"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    phone: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    role: Mapped[str] = mapped_column(
        String(20), default="guest", nullable=False
    )

    # Связи с другими таблицами
    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="user",
        foreign_keys="Booking.user_id"
    )

    subscriptions: Mapped[list["Subscription"]] = relationship(
        back_populates="user"
    )

    payments: Mapped[list["Payment"]] = relationship(
        back_populates="user"
    )

    marked_attendances: Mapped[list["Attendance"]] = relationship(
        back_populates="marked_by",
        foreign_keys="Attendance.marked_by_id"
    )

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"


# ============================================================
# 2. STUDIO — танцевальные студии сети
# ============================================================

class Studio(Base):
    __tablename__ = "studios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    address: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    phone: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    # Связи с залами и расписанием
    rooms: Mapped[list["Room"]] = relationship(
        back_populates="studio",
        cascade="all, delete-orphan"
    )

    schedule_slots: Mapped[list["ScheduleSlot"]] = relationship(
        back_populates="studio"
    )

    def __repr__(self):
        return f"<Studio(id={self.id}, name='{self.name}')>"


# ============================================================
# 3. ROOM — залы внутри студий
# ============================================================

class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    studio_id: Mapped[int] = mapped_column(
        ForeignKey("studios.id"), nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    capacity: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    # Связи
    studio: Mapped["Studio"] = relationship(
        back_populates="rooms"
    )

    schedule_slots: Mapped[list["ScheduleSlot"]] = relationship(
        back_populates="room"
    )

    __table_args__ = (
        CheckConstraint("capacity > 0", name="check_room_capacity"),
    )

    def __repr__(self):
        return f"<Room(id={self.id}, name='{self.name}', studio_id={self.studio_id})>"


# ============================================================
# 4. DANCE STYLE — танцевальные направления
# ============================================================

class DanceStyle(Base):
    __tablename__ = "dance_styles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    # Связь с видами занятий
    classes: Mapped[list["Class"]] = relationship(
        back_populates="dance_style"
    )

    def __repr__(self):
        return f"<DanceStyle(id={self.id}, name='{self.name}')>"


# ============================================================
# 5. INSTRUCTOR — преподаватели
# ============================================================

class Instructor(Base):
    __tablename__ = "instructors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    full_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    photo_url: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    bio: Mapped[str | None] = mapped_column(
        String(1000), nullable=True
    )

    # Связь с занятиями
    classes: Mapped[list["Class"]] = relationship(
        back_populates="instructor"
    )

    def __repr__(self):
        return f"<Instructor(id={self.id}, full_name='{self.full_name}')>"


# ============================================================
# 6. CLASS — виды танцевальных занятий
# ============================================================

class Class(Base):
    __tablename__ = "classes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    dance_style_id: Mapped[int] = mapped_column(
        ForeignKey("dance_styles.id"), nullable=False
    )

    instructor_id: Mapped[int] = mapped_column(
        ForeignKey("instructors.id"), nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    level: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    capacity: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    # Связи
    dance_style: Mapped["DanceStyle"] = relationship(
        back_populates="classes"
    )

    instructor: Mapped["Instructor"] = relationship(
        back_populates="classes"
    )

    schedule_slots: Mapped[list["ScheduleSlot"]] = relationship(
        back_populates="dance_class"
    )

    __table_args__ = (
        CheckConstraint(
            "duration_minutes > 0",
            name="check_class_duration"
        ),
        CheckConstraint(
            "capacity > 0",
            name="check_class_capacity"
        ),
    )

    def __repr__(self):
        return f"<Class(id={self.id}, title='{self.title}')>"


# ============================================================
# 7. SCHEDULE SLOT — конкретные занятия в расписании
# ============================================================

class ScheduleSlot(Base):
    __tablename__ = "schedule_slots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    class_id: Mapped[int] = mapped_column(
        ForeignKey("classes.id"), nullable=False
    )

    studio_id: Mapped[int] = mapped_column(
        ForeignKey("studios.id"), nullable=False
    )

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id"), nullable=False
    )

    starts_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )

    ends_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    capacity: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="scheduled", nullable=False
    )

    # Связи
    dance_class: Mapped["Class"] = relationship(
        back_populates="schedule_slots"
    )

    studio: Mapped["Studio"] = relationship(
        back_populates="schedule_slots"
    )

    room: Mapped["Room"] = relationship(
        back_populates="schedule_slots"
    )

    bookings: Mapped[list["Booking"]] = relationship(
        back_populates="schedule_slot"
    )

    __table_args__ = (
        CheckConstraint(
            "ends_at > starts_at",
            name="check_schedule_time"
        ),
        CheckConstraint(
            "capacity > 0",
            name="check_schedule_capacity"
        ),
        CheckConstraint(
            "status IN ('scheduled', 'cancelled', 'completed')",
            name="check_schedule_status"
        ),
    )

    def __repr__(self):
        return f"<ScheduleSlot(id={self.id}, starts_at='{self.starts_at}')>"


# ============================================================
# 8. BOOKING — записи гостей на занятия
# ============================================================

class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )

    schedule_slot_id: Mapped[int] = mapped_column(
        ForeignKey("schedule_slots.id"), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="booked", nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=get_current_time,
        nullable=False
    )

    # Связи
    user: Mapped["User"] = relationship(
        back_populates="bookings",
        foreign_keys=[user_id]
    )

    schedule_slot: Mapped["ScheduleSlot"] = relationship(
        back_populates="bookings"
    )

    attendance: Mapped["Attendance | None"] = relationship(
        back_populates="booking",
        uselist=False,
        cascade="all, delete-orphan"
    )

    subscription_visit: Mapped["SubscriptionVisit | None"] = relationship(
        back_populates="booking",
        uselist=False
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('booked', 'cancelled', 'attended', 'no_show')",
            name="check_booking_status"
        ),
        # Один гость может иметь только одну активную запись
        # на конкретное занятие.
        # Отменённые записи не мешают повторной записи.
        Index(
            "uq_booking_active_user_slot",
            "user_id",
            "schedule_slot_id",
            unique=True,
            sqlite_where=(status == "booked")
        ),
    )

    def __repr__(self):
        return (
            f"<Booking(id={self.id}, user_id={self.user_id}, "
            f"schedule_slot_id={self.schedule_slot_id}, status='{self.status}')>"
        )


# ============================================================
# 9. ATTENDANCE — учёт посещений
# ============================================================

class Attendance(Base):
    __tablename__ = "attendances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    booking_id: Mapped[int] = mapped_column(
        ForeignKey("bookings.id"), unique=True, nullable=False
    )

    marked_by_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )

    marked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=get_current_time,
        nullable=False
    )

    # Связи
    booking: Mapped["Booking"] = relationship(
        back_populates="attendance"
    )

    marked_by: Mapped["User"] = relationship(
        back_populates="marked_attendances",
        foreign_keys=[marked_by_id]
    )

    def __repr__(self):
        return f"<Attendance(id={self.id}, booking_id={self.booking_id})>"


# ============================================================
# 10. SUBSCRIPTION PLAN — тарифы абонементов
# ============================================================

class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    visits_count: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    price: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    validity_days: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    # Связь с купленными абонементами
    subscriptions: Mapped[list["Subscription"]] = relationship(
        back_populates="plan"
    )

    __table_args__ = (
        CheckConstraint(
            "visits_count > 0",
            name="check_plan_visits"
        ),
        CheckConstraint(
            "price >= 0",
            name="check_plan_price"
        ),
        CheckConstraint(
            "validity_days > 0",
            name="check_plan_validity"
        ),
    )

    def __repr__(self):
        return f"<SubscriptionPlan(id={self.id}, name='{self.name}')>"


# ============================================================
# 11. SUBSCRIPTION — купленные абонементы гостей
# ============================================================

class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )

    plan_id: Mapped[int] = mapped_column(
        ForeignKey("subscription_plans.id"), nullable=False
    )

    purchased_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=get_current_time,
        nullable=False
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    visits_total: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    visits_used: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="pending", nullable=False
    )

    # Связи
    user: Mapped["User"] = relationship(
        back_populates="subscriptions"
    )

    plan: Mapped["SubscriptionPlan"] = relationship(
        back_populates="subscriptions"
    )

    visits: Mapped[list["SubscriptionVisit"]] = relationship(
        back_populates="subscription",
        cascade="all, delete-orphan"
    )

    payments: Mapped[list["Payment"]] = relationship(
        back_populates="subscription"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'active', 'expired', 'cancelled')",
            name="check_subscription_status"
        ),
        CheckConstraint(
            "visits_total > 0",
            name="check_subscription_total"
        ),
        CheckConstraint(
            "visits_used >= 0 AND visits_used <= visits_total",
            name="check_subscription_used"
        ),
    )

    def __repr__(self):
        return (
            f"<Subscription(id={self.id}, user_id={self.user_id}, "
            f"status='{self.status}')>"
        )


# ============================================================
# 12. SUBSCRIPTION VISIT — списания занятий с абонементов
# ============================================================

class SubscriptionVisit(Base):
    __tablename__ = "subscription_visits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    subscription_id: Mapped[int] = mapped_column(
        ForeignKey("subscriptions.id"), nullable=False
    )

    booking_id: Mapped[int] = mapped_column(
        ForeignKey("bookings.id"), unique=True, nullable=False
    )

    used_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=get_current_time,
        nullable=False
    )

    # Связи
    subscription: Mapped["Subscription"] = relationship(
        back_populates="visits"
    )

    booking: Mapped["Booking"] = relationship(
        back_populates="subscription_visit"
    )

    def __repr__(self):
        return (
            f"<SubscriptionVisit(id={self.id}, "
            f"subscription_id={self.subscription_id})>"
        )


# ============================================================
# 13. PAYMENT — платежи гостей
# ============================================================

class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )

    subscription_id: Mapped[int | None] = mapped_column(
        ForeignKey("subscriptions.id"), nullable=True
    )

    amount: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3), default="EUR", nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="pending", nullable=False
    )

    provider: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=get_current_time,
        nullable=False
    )

    # Связи
    user: Mapped["User"] = relationship(
        back_populates="payments"
    )

    subscription: Mapped["Subscription | None"] = relationship(
        back_populates="payments"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'paid', 'cancelled', 'refunded')",
            name="check_payment_status"
        ),
        CheckConstraint(
            "amount >= 0",
            name="check_payment_amount"
        ),
    )

    def __repr__(self):
        return (
            f"<Payment(id={self.id}, user_id={self.user_id}, "
            f"amount={self.amount}, status='{self.status}')>"
        )
