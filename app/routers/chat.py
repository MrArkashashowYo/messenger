from fastapi import APIRouter, Request 
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse # <-- ДОБАВЬТЕ ЭТОТ ИМПОРТ
from sqlalchemy.orm import Session
from app.database import get_db

# ... остальной код ...

# Определяем роутер с префиксом
router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)

# Подключаем шаблоны
templates = Jinja2Templates(directory="templates")


# Замените старую заглушку на эту функцию:
@router.get("/", response_class=HTMLResponse)
async def chat_page(request: Request):
    # Здесь позже будет логика получения всех чатов пользователя
    return templates.TemplateResponse("chat/main_chat.html", {"request": request})