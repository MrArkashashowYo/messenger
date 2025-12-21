from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
# from fastapi.templating import Jinja2Templates
from app.database import engine, Base
from app.routers import auth, chat  # Теперь это правильно!
import jwt
from fastapi import APIRouter, Response, status
from pydantic import BaseModel
from app.database import get_db # Или get_session, в зависимости от того, что у вас есть
from app.models import User, Message # <<< ДОБАВИТЬ: Реальные модели
from app.services import auth_service
from datetime import datetime, timedelta
from app.routers import messages # <<< ДОБАВИТЬ
# from pathlib import Path # <<< Добавляем импорт
# Автоматически создаем таблицы в БД (SQLite)
Base.metadata.create_all(bind=engine)

app = FastAPI()
# BASE_DIR = Path(__file__).resolve().parent
# Подключаем Jinja2 для рендеринга HTML
# templates = Jinja2Templates(directory=str(BASE_DIR / "templates")) # <<< ИСПРАВЛЕНИЕ

# Подключаем статику (CSS, картинки)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Подключаем маршруты
app.include_router(auth.router)
app.include_router(messages.router) # <<< ДОБАВИТЬ (после app.include_router(auth.router))
app.include_router(chat.router)

# Главная страница, которая редиректит на вход
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})

# Запуск приложения: uvicorn main:app --reload



router = APIRouter(prefix="/auth")

SECRET_KEY = "your_secret_key"  # замените на реальный секрет

class RegisterForm(BaseModel):
    username: str
    password: str

class LoginForm(BaseModel):
    username: str
    password: str

@router.post("/register")
def register(form: RegisterForm):
    session = get_session()
    user_exists = session.query(User).filter_by(username=form.username).first()
    if user_exists:
        raise HTTPException(status_code=400, detail="User already exists")
    hashed_password = auth_service.hash_password(form.password)
    user = User(username=form.username, password=hashed_password)
    session.add(user)
    session.commit()
    session.close()
    return {"message": "User registered"}

@router.post("/login")
def login(form: LoginForm, response: Response):
    session = get_session()
    user = session.query(User).filter_by(username=form.username).first()
    session.close()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    if not auth_service.verify_password(form.password, user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    # Создаем токен
    token = jwt.encode(
        {"sub": user.username, "exp": datetime.now() + timedelta(hours=1)},
        SECRET_KEY,
        algorithm="HS256"
    )
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax"
    )
    # Можно вернуть redirect на /chat
    response.status_code = status.HTTP_303_SEE_OTHER
    response.headers["Location"] = "/chat"
    return response

from fastapi import APIRouter, Request, HTTPException, Depends


router = APIRouter()


def get_current_user(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")
        # Тут может быть проверка, есть ли пользователь в базе, если нужно
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/chat")
def chat_page(request: Request, user=Depends(get_current_user)):
    return {"message": f"Welcome to chat, {user}"}
