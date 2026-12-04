from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from config import settings

engine = create_async_engine(settings.database_url)
async_session = async_sessionmaker(engine, expire_on_commit=False)

if settings.DB_BACKEND == "sqlite":
    @event.listens_for(engine.sync_engine, "connect")
    def enable_foreign_keys(connection, _):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

class Base(AsyncAttrs, DeclarativeBase):
    pass

async def async_main():
    from app.database import models  # register tables before create_all
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
