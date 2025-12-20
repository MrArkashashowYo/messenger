from sqlalchemy.orm import Session
from .. import models, schemas

class ChatService:
    def __init__(self, db: Session):
        self.db = db

    def create_message(self, user_id: int, chat_id: int, content: str):
        new_message = models.Message(
            sender_id=user_id,
            chat_id=chat_id,
            content=content
        )
        self.db.add(new_message)
        self.db.commit()
        self.db.refresh(new_message)
        return new_message

    def get_messages(self, chat_id: int):
        return self.db.query(models.Message).filter(
            models.Message.chat_id == chat_id
        ).all()