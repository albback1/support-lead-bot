from datetime import datetime, timedelta
from sqlalchemy import select, update
from app.database.models import User, Ban
from app.database.database import async_session

async def set_user(tg_id: int, username: str | None, full_name: str | None):
    async with async_session() as session:
        if not await session.scalar(select(User).where(User.tg_id == tg_id)):
            session.add(User(tg_id=tg_id, username=username, full_name=full_name))
            await session.commit()

async def ban_user_auto(tg_id: int, reason: str):
    await set_user(tg_id, None, None)
    async with async_session() as session:
        session.add(Ban(tg_id=tg_id, reason=reason[:500],
                        expires_at=datetime.now() + timedelta(days=7)))
        await session.commit()

async def ban_user_man(tg_id: int):
    async with async_session() as session:
        await session.execute(update(Ban).where(Ban.tg_id == tg_id).values(
            expires_at=datetime.now() - timedelta(seconds=1), is_permanent=False))
        await session.commit()
