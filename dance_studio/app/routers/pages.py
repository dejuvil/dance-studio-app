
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
        "date": "10 ноября",
        "time": "18:00 – 19:00",
        "level": "Средний",
        "description": "Танцевальное направление на каблуках, сочетающее пластику, технику и выразительность."
    },
    {
        "id": 2,
        "name": "Strip Dance",
        "teacher": "Мария Иванова",
        "studio": "Студия на Арбате",
        "date": "10 ноября",
        "time": "19:00 – 20:00",
        "level": "Начальный",
        "description": "Занятие, направленное на развитие пластики, координации и уверенности в движениях."
    },
    {
        "id": 3,
        "name": "Contemporary",
        "teacher": "Екатерина Волкова",
        "studio": "Студия на Тверской",
        "date": "11 ноября",
        "time": "17:00 – 18:30",
        "level": "Продвинутый",
        "description": "Современная хореография, работа с телом, пространством и музыкальностью."
    },
    {
        "id": 4,
        "name": "Jazz Funk",
        "teacher": "Александра Петрова",
        "studio": "Студия на Арбате",
        "date": "11 ноября",
        "time": "19:00 – 20:00",
        "level": "Средний",
        "description": "Энергичное танцевальное направление с элементами джаза и хип-хопа."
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


# Страница конкретного занятия
@router.get("/lessons/{lesson_id}")
async def lesson_detail(request: Request, lesson_id: int):

    lesson = next(
        (item for item in lessons if item["id"] == lesson_id),
        None
    )

    if lesson is None:
        raise HTTPException(status_code=404, detail="Занятие не найдено")

    return templates.TemplateResponse(
        request=request,
        name="lesson_detail.html",
        context={"lesson": lesson}
    )
