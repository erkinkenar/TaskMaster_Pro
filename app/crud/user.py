from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.crud.base import CRUDBase
from app.models.user import RoleEnum, User
from app.schemas.user import UserCreate

# Kullanıcılar için özel bir Update şeması oluşturmadığımız için şimdilik UserCreate'i tutucu olarak veriyoruz.
# İleride UserUpdate şeması eklersek burayı değiştirebiliriz.
class CRUDUser(CRUDBase[User, UserCreate, UserCreate]):
    
    async def get_by_email(self, db: AsyncSession, *, email: str) -> User | None:
        """Email adresine göre kullanıcıyı bulur (Login olurken lazım olacak)."""
        statement = select(User).where(User.email == email)
        result = await db.exec(statement)
        return result.first()

    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        """Kullanıcı oluşturur ancak şifreyi veritabanına kaydetmeden önce hash'ler."""
        db_obj = User(
            email=obj_in.email,
            hashed_password=get_password_hash(obj_in.password),
            full_name=obj_in.full_name,
            role=RoleEnum.USER, # Yeni kayıt olan herkes standart kullanıcıdır
            is_active=True
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def authenticate(self, db: AsyncSession, *, email: str, password: str) -> User | None:
        """Login işleminde email ve şifrenin doğruluğunu kontrol eder."""
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def is_active(self, user: User) -> bool:
        """Kullanıcının hesabı aktif mi kontrolü."""
        return user.is_active

    def is_admin(self, user: User) -> bool:
        """Kullanıcının Admin yetkisi var mı kontrolü."""
        return user.role == RoleEnum.ADMIN

# Başka dosyalardan user.get() veya user.create() diyebilmek için bu nesneyi dışarı aktarıyoruz
user = CRUDUser(User)