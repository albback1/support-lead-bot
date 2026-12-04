"""Original in-process flood controls with database-backed bans."""
import asyncio
import logging
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from sqlalchemy import select, or_
from app.database.database import async_session
from app.database.models import User, Ban
from config import ADMIN_ID

logger = logging.getLogger(__name__)

@dataclass
class MessageRecord:
    timestamp: float

class AntiSpamChecker:
    def __init__(self):
        self.user_messages = defaultdict(lambda: deque(maxlen=5))
        self.temp_blocks = {}
        self.last_command = {}

    async def check_and_process(self, user_id, username=None, full_name=None, message_text=None):
        if user_id == ADMIN_ID:
            return True, "ADMIN"
        banned, reason = await self._check_ban(user_id)
        if banned:
            return False, reason
        if self._is_temp_blocked(user_id):
            return False, "Временная блокировка (флуд)"
        await self._update_user(user_id, username, full_name)
        if message_text:
            if message_text.startswith('/support') and self._has_command_cooldown(user_id):
                return False, "Подождите 30 секунд между запросами /support"
            if await self._detect_flood(user_id, message_text):
                self.temp_blocks[user_id] = time.monotonic()
                await self._handle_flood(user_id, message_text)
                return False, "Обнаружен флуд"
        return True, "OK"

    async def _check_ban(self, user_id):
        try:
            async with async_session() as session:
                ban = await session.scalar(select(Ban).where(
                    Ban.tg_id == user_id,
                    or_(Ban.expires_at.is_(None), Ban.expires_at > datetime.now())
                ).order_by(Ban.banned_at.desc()))
                if ban:
                    return True, "Доступ временно ограничен модератором."
        except Exception:
            logger.error("Ban lookup failed; access denied")
            return True, "Проверка доступа временно недоступна"
        return False, ""

    def _is_temp_blocked(self, user_id):
        started = self.temp_blocks.get(user_id)
        if started is None:
            return False
        if time.monotonic() - started < 300:
            return True
        del self.temp_blocks[user_id]
        self.user_messages.pop(user_id, None)
        return False

    async def _update_user(self, user_id, username, full_name):
        async with async_session() as session:
            user = await session.scalar(select(User).where(User.tg_id == user_id))
            if user is None:
                user = User(tg_id=user_id, username=username, full_name=full_name,
                            message_count=0)
                session.add(user)
            user.username = username
            user.full_name = full_name
            user.message_count += 1
            user.last_message_time = datetime.now()
            await session.commit()

    async def _detect_flood(self, user_id, message_text):
        messages = self.user_messages[user_id]
        messages.append(MessageRecord(time.monotonic()))
        fast_three = len(messages) >= 3 and messages[-1].timestamp - messages[-3].timestamp <= 1
        fast_five = len(messages) >= 5 and messages[-1].timestamp - messages[-5].timestamp <= 3
        if fast_three or fast_five:
            self.user_messages.pop(user_id, None)
            return True
        return False

    def _has_command_cooldown(self, user_id):
        now = time.monotonic()
        if user_id in self.last_command and now - self.last_command[user_id] < 30:
            return True
        self.last_command[user_id] = now
        return False

    async def _handle_flood(self, user_id, message_text):
        async with async_session() as session:
            user = await session.scalar(select(User).where(User.tg_id == user_id))
            if user:
                user.warnings_count += 1
                if user.warnings_count >= 3:
                    session.add(Ban(tg_id=user_id, reason="Repeated flooding",
                                    expires_at=datetime.now() + timedelta(days=1)))
                await session.commit()

    def cleanup_old_data(self):
        now = time.monotonic()
        for user_id in list(self.user_messages):
            messages = self.user_messages[user_id]
            while messages and now - messages[0].timestamp > 10:
                messages.popleft()
            if not messages:
                del self.user_messages[user_id]
        for mapping, ttl in ((self.temp_blocks, 300), (self.last_command, 30)):
            for user_id in list(mapping):
                if now - mapping[user_id] >= ttl:
                    del mapping[user_id]

checker = AntiSpamChecker()

async def cleanup_task():
    while True:
        checker.cleanup_old_data()
        await asyncio.sleep(60)
