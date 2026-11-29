
from app.database.database import SessionLocal
from app.models.lesson import LessonType, Studio, WeeklySchedule
from app.models.user import User
from app.services.auth_service import hash_password, verify_password
from passlib.exc import UnknownHashError

LESSON_TYPES = [
    {
        "slug": "frame-up-strip",
        "name": "Frame Up Strip",
        "teacher": "Анастасия Белова",
        "level": "Средний",
        "description": (
            "Танцевальное направление, объединяющее пластику, "
            "элементы стрип-пластики, музыкальность и работу "
            "с линиями тела. На занятии изучаем технику, "
            "переходы, координацию и выразительность движений."
        )
    },
    {
        "slug": "high-heels",
        "name": "High Heels",
        "teacher": "Мария Соколова",
        "level": "Начальный / Средний",
        "description": (
            "Танцы на каблуках с акцентом на уверенность, "
            "пластику, женственность и сценическую подачу. "
            "Изучаем базовую технику, походку, баланс "
            "и хореографические комбинации."
        )
    },
    {
        "slug": "hip-hop",
        "name": "Hip Hop",
        "teacher": "Даниил Орлов",
        "level": "Все уровни",
        "description": (
            "Энергичное направление уличной танцевальной культуры. "
            "Работаем с грувом, ритмом, изоляциями, базовыми "
            "элементами и свободой движения."
        )
    },
    {
        "slug": "stretching",
        "name": "Stretching",
        "teacher": "Екатерина Миронова",
        "level": "Все уровни",
        "description": (
            "Занятие для развития гибкости, мобильности "
            "суставов и контроля над телом. Включает динамическую "
            "и статическую растяжку, упражнения на шпагаты "
            "и расслабление мышц."
        )
    },
    {
        "slug": "dancehall",
        "name": "Dancehall",
        "teacher": "Полина Васильева",
        "level": "Средний",
        "description": (
            "Яркое направление, основанное на ямайской "
            "танцевальной культуре. Изучаем характерные движения, "
            "ритмику, работу корпуса, энергетику и комбинации."
        )
    },
    {
        "slug": "house",
        "name": "House",
        "teacher": "Артём Ковалёв",
        "level": "Начальный / Средний",
        "description": (
            "Свободное танцевальное направление с быстрым "
            "футворком, пластикой корпуса и музыкальностью. "
            "Изучаем базовые шаги, джек, грув и импровизацию."
        )
    },
    {
        "slug": "vogue",
        "name": "Vogue",
        "teacher": "Виктория Романова",
        "level": "Средний",
        "description": (
            "Направление, основанное на выразительных позах, "
            "линейности, модельной походке и работе рук. "
            "Развиваем артистизм, координацию и индивидуальный стиль."
        )
    },
    {
        "slug": "jazz-funk",
        "name": "Jazz-Funk",
        "teacher": "Александра Фролова",
        "level": "Начальный / Средний",
        "description": (
            "Динамичная хореография, сочетающая джазовую технику "
            "и энергетику современных танцевальных стилей. "
            "Работаем над акцентами, пластикой, координацией "
            "и выразительной подачей."
        )
    },
    {
        "slug": "contemporary",
        "name": "Contemporary",
        "teacher": "Елизавета Андреева",
        "level": "Средний",
        "description": (
            "Современная танцевальная практика, в которой "
            "соединяются работа с пространством, дыханием, "
            "балансом и естественной пластикой тела. "
            "Изучаем floorwork, перемещения и хореографию."
        )
    }
]


WEEKLY_SCHEDULE = [
    (0, "18:00", "19:30", "frame-up-strip"),
    (0, "19:30", "21:00", "high-heels"),
    (0, "21:00", "22:30", "stretching"),

    (1, "18:00", "19:30", "hip-hop"),
    (1, "19:30", "21:00", "jazz-funk"),
    (1, "21:00", "22:30", "vogue"),

    (2, "18:00", "19:30", "contemporary"),
    (2, "19:30", "21:00", "dancehall"),
    (2, "21:00", "22:30", "stretching"),

    (3, "18:00", "19:30", "house"),
    (3, "19:30", "21:00", "high-heels"),
    (3, "21:00", "22:30", "frame-up-strip"),

    (4, "18:00", "19:30", "dancehall"),
    (4, "19:30", "21:00", "hip-hop"),
    (4, "21:00", "22:30", "vogue"),

    (5, "10:00", "11:30", "stretching"),
    (5, "11:30", "13:00", "contemporary"),
    (5, "13:00", "14:30", "jazz-funk"),
    (5, "14:30", "16:00", "house"),

    (6, "10:00", "11:30", "high-heels"),
    (6, "11:30", "13:00", "frame-up-strip"),
    (6, "13:00", "14:30", "dancehall"),
    (6, "14:30", "16:00", "contemporary"),
]


CLIENT_NAMES = [
    "Анна Иванова",
    "Мария Петрова",
    "Екатерина Смирнова",
    "Александра Соколова",
    "Дарья Кузнецова",
    "Полина Попова",
    "Анастасия Васильева",
    "Виктория Павлова",
    "Елизавета Семёнова",
    "Ксения Голубева",
    "София Виноградова",
    "Алина Богданова",
    "Юлия Воробьёва",
    "Ольга Фёдорова",
    "Ирина Михайлова",
    "Наталья Белова",
    "Татьяна Морозова",
    "Валерия Волкова",
    "Елена Алексеева",
    "Кристина Лебедева"
]



def create_test_users(db):
    users = [
        {
            "username": "admin",
            "password": "admin123",
            "role": "admin",
            "full_name": "Администратор студии"
        }
    ]

    for index, full_name in enumerate(CLIENT_NAMES, start=1):
        users.append({
            "username": f"client{index:02d}",
            "password": "123456",
            "role": "client",
            "full_name": full_name
        })

    for user_data in users:
        existing_user = db.query(User).filter(
            User.username == user_data["username"]
        ).first()

        if existing_user is None:
            user = User(
                username=user_data["username"],
                password_hash=hash_password(user_data["password"]),
                role=user_data["role"],
                full_name=user_data["full_name"],
                is_active=True
            )
            db.add(user)

        else:
            # Исправляем пароль, если он хранится в старом формате
            try:
                verify_password(
                    user_data["password"],
                    existing_user.password_hash
                )

            except (UnknownHashError, ValueError):
                existing_user.password_hash = hash_password(
                    user_data["password"]
                )

            # Заполняем имя, если оно отсутствует
            if not existing_user.full_name:
                existing_user.full_name = user_data["full_name"]

    db.commit()


def seed_database():
    db = SessionLocal()

    try:
        # 1. Создаём каталог занятий
        existing_lessons = {
            lesson.slug: lesson
            for lesson in db.query(LessonType).all()
        }

        for lesson_data in LESSON_TYPES:
            if lesson_data["slug"] not in existing_lessons:
                lesson = LessonType(
                    **lesson_data,
                    duration_minutes=90
                )
                db.add(lesson)

        db.commit()

        # 2. Создаём единственную студию
        studio = db.query(Studio).filter(
            Studio.name == "Студия на Октябрьской"
        ).first()

        if studio is None:
            studio = Studio(
                name="Студия на Октябрьской",
                address="Октябрьская"
            )
            db.add(studio)
            db.commit()
            db.refresh(studio)

        # 3. Получаем все направления из базы
        lessons_by_slug = {
            lesson.slug: lesson
            for lesson in db.query(LessonType).all()
        }

        # 4. Заполняем повторяющееся расписание
        existing_slots = db.query(WeeklySchedule).count()

        if existing_slots == 0:
            for day, start, end, slug in WEEKLY_SCHEDULE:
                lesson = lessons_by_slug[slug]

                schedule_entry = WeeklySchedule(
                    day_of_week=day,
                    start_time=start,
                    end_time=end,
                    lesson_type_id=lesson.id,
                    studio_id=studio.id
                )
                db.add(schedule_entry)

            db.commit()

        # 5. Создаём администратора и тестовых клиентов
        create_test_users(db)

        print("База данных успешно заполнена.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
