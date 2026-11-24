
from app.database.database import SessionLocal
from app.models.lesson import LessonType, Studio, WeeklySchedule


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


# ID направлений будут получены из базы по slug.
# Формат:
# день недели, время начала, время окончания, slug занятия

WEEKLY_SCHEDULE = [

    # ПОНЕДЕЛЬНИК

    (0, "18:00", "19:30", "frame-up-strip"),
    (0, "19:30", "21:00", "high-heels"),
    (0, "21:00", "22:30", "stretching"),

    # ВТОРНИК

    (1, "18:00", "19:30", "hip-hop"),
    (1, "19:30", "21:00", "jazz-funk"),
    (1, "21:00", "22:30", "vogue"),

    # СРЕДА

    (2, "18:00", "19:30", "contemporary"),
    (2, "19:30", "21:00", "dancehall"),
    (2, "21:00", "22:30", "stretching"),

    # ЧЕТВЕРГ

    (3, "18:00", "19:30", "house"),
    (3, "19:30", "21:00", "high-heels"),
    (3, "21:00", "22:30", "frame-up-strip"),

    # ПЯТНИЦА

    (4, "18:00", "19:30", "dancehall"),
    (4, "19:30", "21:00", "hip-hop"),
    (4, "21:00", "22:30", "vogue"),

    # СУББОТА

    (5, "10:00", "11:30", "stretching"),
    (5, "11:30", "13:00", "contemporary"),
    (5, "13:00", "14:30", "jazz-funk"),
    (5, "14:30", "16:00", "house"),

    # ВОСКРЕСЕНЬЕ

    (6, "10:00", "11:30", "high-heels"),
    (6, "11:30", "13:00", "frame-up-strip"),
    (6, "13:00", "14:30", "dancehall"),
    (6, "14:30", "16:00", "contemporary"),
]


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

        print("База данных успешно заполнена.")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()
