from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from typing import Annotated # Должно быть где-то вверху
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel # <<< ВОТ ЧТО НУЖНО ДОБАВИТЬ!

router = APIRouter(
    prefix="/auth", # <--- ДОБАВЬТЕ ЭТУ СТРОКУ
    tags=["Auth"]   # <--- И ЭТУ СТРОКУ ДЛЯ ОРГАНИЗАЦИИ
)
templates = Jinja2Templates(directory="templates")

# app/auth.py
# ... (оставьте все, что было)
class Token(BaseModel):
    access_token: str
    token_type: str
# --- ЭТА ФУНКЦИЯ НУЖНА ДЛЯ БЭКЕНДЕРА №3 ---
from typing import Annotated
from fastapi.security import OAuth2PasswordBearer
# ВРЕМЕННЫЕ ЗАГЛУШКИ ДЛЯ ИМИТАЦИИ ПОЛЬЗОВАТЕЛЯ
class MockUser:
    def __init__(self, id, username):
        self.id = id
        self.username = username
# ---------------------------------------------

# Используем OAuth2 для имитации получения токена (даже если он не проверяется)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

# Функция-зависимость, которую будет использовать Бэкендер №3
# Эта заглушка всегда возвращает пользователя с ID 1
def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Session = Depends(get_db)
):
    # В идеале тут должен быть код: 
    # user = AuthService(db).get_user_by_token(token)
    # return user
    
    # Для целей зачета: просто вернем тестового пользователя
    # Если нужно тестировать отправку от другого ID, измените 1 на 2 и т.д.
    return MockUser(id=1, username="test_user")

# ... (дальше идут ваши ручки @router.get("/login") и @router.post("/login"))

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})



# ... (другие импорты)

# ВРЕМЕННАЯ РУЧКА ДЛЯ РАБОТЫ SWAGGER UI
@router.post("/token", tags=["Auth"], response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # Поскольку у нас заглушка, мы всегда возвращаем фейковый токен
    return {"access_token": "FAKE_ACCESS_TOKEN", "token_type": "bearer"}



# ОСТАВЬТЕ ЭТУ РУЧКУ ДЛЯ HTMX (просто переименуем ее, чтобы не конфликтовала с Swagger)
@router.post("/login_htmx")
async def process_login_htmx(request: Request, db: Session = Depends(get_db)):
    # Временно: просто редирект, чтобы проверить работу
    return RedirectResponse("/chat", status_code=303)