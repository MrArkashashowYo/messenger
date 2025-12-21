from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from fastapi.templating import Jinja2Templates
import os
# --- ИМПОРТЫ ИЗ ТВОЕГО ПРОЕКТА (ПРОВЕРЬ ПУТИ!) ---
from app.database import get_db # Функция получения сессии БД
from app.models import Message, User # <<< ИСПРАВЛЕНО: Добавляем реальную модель User для запросов к БД
from . import auth # <<< ИСПРАВЛЕНО: Импорт в той же папке
from app.models import Message, User # (Оставляем, как в последней версии)
# app/routers/messages.py

# Добавляем корневой каталог проекта в пути Python, чтобы можно было импортировать main
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) # <<< ИСПРАВЛЕНИЕ ТУТ!
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
# Настройка шаблонов
# templates = Jinja2Templates(directory="templates")

router = APIRouter(
    prefix="/api",
    tags=["messages"]
)

# Схема для получения данных (Pydantic)
class MessageCreate(BaseModel):
    receiver_id: int
    content: str

# ----------------------------------------------------------------
# ЗАДАНИЕ 1: POST Отправка сообщения (возвращает 204)
# ----------------------------------------------------------------
@router.post("/messages/send", status_code=204)
def send_message(
    msg_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: auth.MockUser = Depends(auth.get_current_user) # <<< ИСПРАВЛЕНО: Используем auth.MockUser и auth.get_current_user
):
 # 1. Создаем объект сообщения
    new_message = Message(
        sender_id=current_user.id,
        receiver_id=msg_data.receiver_id,
        content=msg_data.content
    )

    # 2. Сохраняем в БД
    db.add(new_message)
    db.commit()
    db.refresh(new_message)

# 3. Возвращаем 204 (HTMX поймет, что все ок, и очистит форму)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ----------------------------------------------------------------
# ЗАДАНИЕ 2: GET Список контактов (HTML Фрагмент)
# ----------------------------------------------------------------
@router.get("/contacts")
def get_contacts(
    request: Request,
    db: Session = Depends(get_db),
    current_user: auth.MockUser = Depends(auth.get_current_user) # <<< ИСПРАВЛЕНО
):
    # Берем всех пользователей кроме себя
    users = db.query(User).filter(User.id != current_user.id).all() # <<< ИСПРАВЛЕНО: Используем импортированную модель User

    # Возвращаем HTML
    return templates.TemplateResponse(
        "partials/contacts_list.html", 
        {"request": request, "users": users}
    )


# ----------------------------------------------------------------
# ЗАДАНИЕ 3: GET Polling Сообщений (HTML Фрагмент)
# ----------------------------------------------------------------
@router.get("/messages/fragment/{receiver_id}")
def get_messages_fragment(
    receiver_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: auth.MockUser = Depends(auth.get_current_user)
):

# Сложный запрос: найти переписку "Я -> Ему" ИЛИ "Он -> Мне"
    messages = db.query(Message).filter(
        or_(
            and_(Message.sender_id == current_user.id, Message.receiver_id == receiver_id),
            and_(Message.sender_id == receiver_id, Message.receiver_id == current_user.id)
        )
    ).order_by(Message.id.asc()).all() # Сортируем от старых к новым (или message.created_at)

# Возвращаем HTML
    return templates.TemplateResponse( # <<< ИСПРАВЛЕНО
        "partials/contacts_list.html", 
        {
            "request": request, 
            "messages": messages, 
            "current_user_id": current_user.id
        }
    )