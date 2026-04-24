from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from config.settings import settings
from config.logger import logger
from typing import Optional


class DatabaseManager:
    """MongoDB Database Manager (Production Ready)"""

    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None

    async def connect(self) -> None:
        """Connect to MongoDB"""
        try:
            if not settings.MONGO_URI:
                raise ValueError("MONGO_URI not found in settings")

            self.client = AsyncIOMotorClient(settings.MONGO_URI)
            self.db = self.client[settings.MONGO_DB]

            # Test connection
            await self.client.admin.command("ping")

            logger.info(f"Connected to MongoDB: {settings.MONGO_DB}")

        except Exception as e:
            logger.error(f"MongoDB connection failed: {str(e)}")
            raise

    async def disconnect(self) -> None:
        """Disconnect MongoDB"""
        try:
            if self.client is not None:   # ✅ FIX
                self.client.close()
                logger.info("MongoDB disconnected")
        except Exception as e:
            logger.error(f"Error disconnecting MongoDB: {str(e)}")

    def get_db(self) -> AsyncIOMotorDatabase:
        """Get DB instance safely"""
        if self.db is None:   # 🔥 FINAL FIX (IMPORTANT)
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.db

    async def get_collection(self, name: str):
        """Get specific collection"""
        db = self.get_db()
        return db[name]

    async def health_check(self) -> bool:
        """Check DB connection health"""
        try:
            if self.client is not None:   # ✅ FIX
                await self.client.admin.command("ping")
                return True
            return False
        except Exception as e:
            logger.error(f"DB health check failed: {str(e)}")
            return False


# ✅ SINGLE GLOBAL INSTANCE
db_manager = DatabaseManager()


# ✅ Dependency (FastAPI use ke liye best)
def get_db():
    return db_manager.get_db()