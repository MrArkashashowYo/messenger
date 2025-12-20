from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db

# Важно: Сюда вы импортируете свой класс Auth/User Service
# from app.services.auth_service import AuthService 

router = APIRouter(
    prefix="/auth", # <--- ДОБАВЬТЕ ЭТУ СТРОКУ
    tags=["Auth"]   # <--- И ЭТУ СТРОКУ ДЛЯ ОРГАНИЗАЦИИ
)
templates = Jinja2Templates(directory="templates")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})

# Эта ручка будет обрабатывать вход через HTMX
@router.post("/login")
async def process_login(request: Request, db: Session = Depends(get_db)):
    # Здесь будет вызов: AuthService(db).authenticate_user(username, password)
    
    # Временно: просто редирект, чтобы проверить работу
    return RedirectResponse("/chat", status_code=303)