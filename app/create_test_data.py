from sqlalchemy.orm import Session
from .database import engine, Base
from .models import User, Message
from passlib.hash import bcrypt
import random

# Создание таблиц
Base.metadata.create_all(bind=engine)

def create_test_data():
    db = Session(bind=engine)

    # 5-6 тестовых пользователей
    users_data = [
        {"username": "alice", "email": "alice@test.com", "password": "123"},
        {"username": "bob", "email": "bob@test.com", "password": "123"},
        {"username": "charlie", "email": "charlie@test.com", "password": "123"},
        {"username": "dave", "email": "dave@test.com", "password": "123"},
        {"username": "eve", "email": "eve@test.com", "password": "123"},
    ]

    users = []
    for u in users_data:
        user = User(
            username=u["username"],
            email=u["email"],
            hashed_password=bcrypt.hash(u["password"])
        )
        db.add(user)
        users.append(user)
    db.commit()

    # 10-15 тестовых сообщений между пользователями
    for _ in range(15):
        sender = random.choice(users)
        receiver = random.choice([u for u in users if u != sender])
        msg = Message(
            content=f"Message from {sender.username} to {receiver.username}",
            sender_id=sender.id,
            receiver_id=receiver.id
        )
        db.add(msg)
    db.commit()
    db.close()
    print("Test data created!")

if __name__ == "__main__":
    create_test_data()
