import asyncio

from arq.connections import RedisSettings

from app.core.config import settings

async def send_overdue_reminder(ctx, user_email: str, task_title: str):
    """
    Bu fonksiyon arka planda çalışır. Gerçek bir projede burada 
    SendGrid veya AWS SES gibi bir servisle gerçek email gönderilir.
    Biz portfolio projesi olduğu için simülasyon yapıyoruz.
    """
    print(f"📧 [EMAIL GÖNDERİLİYOR] Kime: {user_email} | Konu: Geciken Görev - {task_title}")
    
    # Mailin gitmesi 2 saniye sürüyormuş gibi simüle ediyoruz
    await asyncio.sleep(2) 
    
    print(f"✅ [EMAIL GÖNDERİLDİ] {user_email} adresine hatırlatma başarıyla yapıldı.")
    return True


class WorkerSettings:
    """
    Arq kütüphanesinin arka plan işçisi (Worker) ayarları.
    Sisteme sadece send_overdue_reminder yeteneğini ekliyoruz.
    """
    functions = [send_overdue_reminder]
    
    # Redis bağlantı ayarını .env dosyasından alıyoruz
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)

    @classmethod
    async def on_startup(cls, ctx):
        print("🚀 TaskMaster Pro: Background Worker başarıyla başlatıldı, görevler bekleniyor...")

    @classmethod
    async def on_shutdown(cls, ctx):
        print("🛑 TaskMaster Pro: Background Worker güvenli bir şekilde kapatıldı.")