import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

# Modellerimizde tanımladığımız Enum'ları (Seçenekleri) buraya da alıyoruz
from app.models.task import TaskPriority, TaskStatus


# 1. Ortak Özellikler (Hem veri alırken hem de verirken ortak olanlar)
class TaskBase(BaseModel):
    # Başlık en az 3 karakter olmak zorunda, yoksa API 422 Unprocessable Entity hatası fırlatır!
    title: str = Field(min_length=3, max_length=255, description="Görevin başlığı")
    description: str | None = Field(default=None, description="Görevin detaylı açıklaması")
    status: TaskStatus = Field(default=TaskStatus.TODO)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    due_date: datetime | None = Field(default=None, description="Görevin bitiş tarihi (Opsiyonel)")
    tags: list[str] = Field(default=[])


# 2. Görev Oluştururken (Client'tan Bize Gelen Veri)
class TaskCreate(TaskBase):
    # Oluşturma sırasında TaskBase'deki kurallar aynen geçerli, ek bir şeye gerek yok.
    pass


# 3. Görev Güncellerken (Client'tan Bize Gelen Veri)
# Güncelleme yaparken kullanıcı sadece başlığı veya sadece durumu değiştirmek isteyebilir.
# Bu yüzden buradaki her alanı isteğe bağlı (Optional / None) yapıyoruz.
class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: datetime | None = None
    tags: list[str] | None = None


# 4. API'den Dışarıya Dönen Görev Verisi (BİZDEN Client'a Giden Veri)
class TaskResponse(TaskBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    # SQLAlchemy (SQLModel) objelerini sorunsuzca JSON formatına çevirmek için:
    model_config = ConfigDict(from_attributes=True)