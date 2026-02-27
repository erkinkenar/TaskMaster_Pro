import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime
from sqlmodel import Column, Field, JSON, SQLModel


class TaskStatus(str, Enum):
    """Görevin güncel durumunu belirten seçenekler"""
    TODO = "todo"
    IN_PROGRESS = "in-progress"
    DONE = "done"


class TaskPriority(str, Enum):
    """Görevin önem derecesini belirten seçenekler"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Task(SQLModel, table=True):
    """PostgreSQL'deki 'tasks' tablomuzu temsil eden model"""
    __tablename__ = "tasks"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    title: str = Field(index=True, max_length=255)
    description: str | None = Field(default=None)
    
    status: TaskStatus = Field(default=TaskStatus.TODO)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    
    # Bitiş tarihi (opsiyonel)
    due_date: datetime | None = Field(default=None)
    
    # Etiketler: PostgreSQL'in JSON kolon tipini kullanarak listeyi saklıyoruz
    tags: list[str] = Field(default=[], sa_column=Column(JSON))
    
    # İlişki (Foreign Key): Bu görevin kime ait olduğunu tutar (users tablosundaki id)
    owner_id: uuid.UUID = Field(foreign_key="users.id", index=True)
    
    # Oluşturulma ve güncellenme tarihleri (Audit logs için önemlidir)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True))
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True))
    )