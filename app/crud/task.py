import uuid

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.crud.base import CRUDBase
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class CRUDTask(CRUDBase[Task, TaskCreate, TaskUpdate]):
    
    async def create_with_owner(
        self, db: AsyncSession, *, obj_in: TaskCreate, owner_id: uuid.UUID
    ) -> Task:
        """
        Görev oluştururken, güvenlik gereği kullanıcının ID'sini (owner_id) 
        dışarıdan istemeyiz. Token'dan aldığımız ID'yi buraya otomatik ekleriz.
        """
        # Şemadan gelen veriyi dict'e çeviriyoruz
        obj_in_data = obj_in.model_dump()
        
        # Veritabanı objesini oluştururken owner_id'yi de içine gömüyoruz
        db_obj = self.model(**obj_in_data, owner_id=owner_id)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_multi_by_owner(
        self, db: AsyncSession, *, owner_id: uuid.UUID, skip: int = 0, limit: int = 100
    ) -> list[Task]:
        """
        Kullanıcı kendi görevlerini listelemek istediğinde diğer kullanıcıların 
        görevlerini görmemesi için sadece kendi ID'sine ait olanları getirir.
        """
        statement = select(self.model).where(self.model.owner_id == owner_id).offset(skip).limit(limit)
        result = await db.exec(statement)
        return result.all()

# Başka dosyalardan task.create_with_owner() diyebilmek için dışarı aktarıyoruz
task = CRUDTask(Task)