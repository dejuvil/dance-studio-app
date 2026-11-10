
from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


# Тестовые занятия
lessons = [
    {
        "id": 1,
        "name": "High Heels",
        "teacher": "Анна Смирнова",
        "studio": "Студия на Тверской",
        "date": "2026-11-10",
        "time": "18:00 – 19:00",
        "level": "Средний",
        "description": "Танцевальное направление на каблуках, сочетающее пластику, технику и выразительность."
    },
    {
        "id": 2,
        "name": "Strip Dance",
        "teacher": "Мария Иванова",
        "studio": "Студия на Арбате",
        "date": "2026-11-10",
        "time": "19:00 – 20:00",
        "level": "Начальный",
        "description": "Занятие, направленное на развитие пластики, координации и уверенности в движениях."
    },
    {
        "id": 3,
        "name": "Contemporary",
        "teacher": "Екатерина Волкова",
        "studio": "Студия на Тверской",
        "date": "2026-11-11",
        "time": "17:00 – 18:30",
        "level": "Продвинутый",
        "description": "Современная хореография, работа с телом, пространством и музыкальностью."
    },
    {
        "id": 4,
        "name": "Jazz Funk",
        "teacher": "Александра Петрова",
        "studio": "Студия на Арбате",
        "date": "2026-11-11",
        "time": "19:00 – 20:00",
        "level": "Средний",
        "description": "Энергичное танцевальное направление с элементами джаза и хип-хопа."
    },
    {
        "id": 5,
        "name": "Dancehall",
        "teacher": "Ольга Морозова",
        "studio": "Студия на Тверской",
        "date": "2026-11-12",
        "time": "18:00 – 19:30",
        "level": "Начальный",
        "description": "Яркое танцевальное направление с ямайскими ритмами и выразительными движениями."
    },
    {
        "id": 6,
        "name": "Stretching",
        "teacher": "Елена Кузнецова",
        "studio": "Студия на Арбате",
        "date": "2026-11-13",
        "time": "12:00 – 13:00",
        "level": "Любой",
        "description": "Занятие для развития гибкости, подвижности и расслабления мышц."
    },
    {
        "id": 7,
        "name": "High Heels",
        "teacher": "Анна Смирнова",
        "studio": "Студия на Тверской",
        "date": "2026-11-14",
        "time": "16:00 – 17:00",
        "level": "Средний",
        "description": "Работа над техникой, пластикой и танцевальными комбинациями."
    }
]


# Главная страница
@router.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"lessons": lessons}
    )


# Страница занятия
@router.get("/lessons/{lesson_id}")
async def lesson_detail(request: Request, lesson_id: int):

    lesson = next(
        (item for item in lessons if item["id"] == lesson_id),
        None
    )

    if lesson is None:
        raise HTTPException(
            status_code=404,
            detail="Занятие не найдено"
        )

    return templates.TemplateResponse(
        request=request,
        name="lesson_detail.html",
        context={"lesson": lesson}
    )
# Страница личного кабинета
@router.get("/profile")
async def profile(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={}
    )