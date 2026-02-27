import uuid
from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession

# Hangi model ve şemaların geleceğini önceden bilmediğimiz için jenerik tipler tanımlıyoruz
ModelType = TypeVar("ModelType", bound=SQLModel)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    Standart CRUD (Create, Read, Update, Delete) işlemleri için ana sınıf.
    Bütün tablolarımız bu sınıftaki yetenekleri otomatik olarak devralacak.
    """
    def __init__(self, model: type[ModelType]):
        self.model = model

    async def get(self, db: AsyncSession, id: uuid.UUID) -> ModelType | None:
        """Verilen ID'ye göre tek bir kaydı getirir."""
        statement = select(self.model).where(self.model.id == id)
        result = await db.exec(statement)
        return result.first()

    async def get_multi(self, db: AsyncSession, *, skip: int = 0, limit: int = 100) -> list[ModelType]:
        """Sayfalama (Pagination) mantığıyla birden fazla kaydı getirir."""
        statement = select(self.model).offset(skip).limit(limit)
        result = await db.exec(statement)
        return result.all()

    async def create(self, db: AsyncSession, *, obj_in: CreateSchemaType) -> ModelType:
        """Pydantic şemasından gelen veriyle veritabanında yeni kayıt oluşturur."""
        # Pydantic v2 objesini dict'e çevirip SQLModel objesine dönüştürüyoruz
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(self, db: AsyncSession, *, db_obj: ModelType, obj_in: UpdateSchemaType | dict[str, Any]) -> ModelType:
        """Var olan bir kaydı günceller."""
        obj_data = db_obj.model_dump()
        
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True) # Sadece değiştirilmiş alanları al

        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def remove(self, db: AsyncSession, *, id: uuid.UUID) -> ModelType | None:
        """Verilen ID'ye sahip kaydı veritabanından siler."""
        obj = await self.get(db=db, id=id)
        if obj:
            await db.delete(obj)
            await db.commit()
        return obj