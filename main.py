from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.database import engine, Base
from app.routers import auth, chat # Здесь мы подключаем роутеры (ваши 6 человек)

# Автоматически создаем таблицы в БД (SQLite)
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Подключаем Jinja2 для рендеринга HTML
templates = Jinja2Templates(directory="templates")

# Подключаем статику (CSS, картинки)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Подключаем маршруты
app.include_router(auth.router)
app.include_router(chat.router)

# Главная страница, которая редиректит на вход
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})

# Запуск приложения: uvicorn main:app --reload