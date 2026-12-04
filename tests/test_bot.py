"""Regression tests use the real dispatcher, SQLite and offline Telegram transport."""
import os
os.environ.update(MODE="demo", SQLITE_PATH=":memory:", ADMIN_ID="999")
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch, AsyncMock
from aiogram import Bot
from aiogram.types import Message, Chat, User, Contact
from sqlalchemy import select
from main import create_dispatcher
from app.demo import DemoSession, DemoConversation, create_demo_bot, DEMO_USER
from app.database.database import Base, engine, async_main, async_session
from app.database.models import Ban, User as StoredUser
from app.database import requests as rq
from app.utils.antispam import checker, AntiSpamChecker
from app.texts import ProductTexts
from config import GROUP_ID_CHAT, GROUP_ID_LEAD, Settings, LIMIT_TEXT_MESSAGE
from app.states import Supports

class BotTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.dp = create_dispatcher()

    async def asyncSetUp(self):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        await async_main()
        checker.user_messages.clear()
        checker.temp_blocks.clear()
        checker.last_command.clear()
        self.session = DemoSession()
        self.bot = create_demo_bot(self.session)
        self.conversation = DemoConversation(self.dp, self.bot)
        self.state = self.dp.fsm.get_context(bot=self.bot, chat_id=DEMO_USER.id, user_id=DEMO_USER.id)
        await self.state.clear()

    async def asyncTearDown(self):
        await self.state.clear()
        await self.bot.session.close()
        await engine.dispose()

    async def test_start_persists_visitor(self):
        await self.conversation.send(text="/start")
        async with async_session() as session:
            self.assertIsNotNone(await session.scalar(select(StoredUser).where(StoredUser.tg_id == DEMO_USER.id)))
        self.assertIn("демонстрационный", self.session.calls[-1].text)

    async def test_all_nine_product_cards(self):
        keys = [k for k in vars(ProductTexts) if k.startswith('MODEL_')]
        self.assertEqual(len(keys), 9)
        for key in keys:
            await self.conversation.send(callback=f"product_{key.lower()}")
            texts = [m.text for m in self.session.calls if getattr(m, 'text', None)]
            self.assertIn(getattr(ProductTexts, key)['title'], texts[-1])
            self.assertEqual(self.session.calls[-1].__api_method__, 'answerCallbackQuery')

    async def test_telegram_lead_without_username(self):
        visitor = DEMO_USER.model_copy(update={'username': None})
        await self.conversation.send(callback='tg_chat', user=visitor)
        leads = [m for m in self.session.calls if getattr(m, 'chat_id', None) == GROUP_ID_LEAD]
        self.assertEqual(len(leads), 1)
        self.assertIn(str(visitor.id), leads[0].text)
        self.assertNotIn('@None', leads[0].text)

    async def test_own_phone_contact(self):
        await self.conversation.send(contact=Contact(user_id=DEMO_USER.id, phone_number='DEMO_CONTACT', first_name='Demo'))
        self.assertTrue(any(getattr(m,'chat_id',None) == GROUP_ID_LEAD for m in self.session.calls))

    async def test_foreign_phone_rejected(self):
        await self.conversation.send(contact=Contact(user_id=404, phone_number='DEMO_CONTACT', first_name='Demo'))
        self.assertFalse(any(getattr(m,'chat_id',None) == GROUP_ID_LEAD for m in self.session.calls))

    async def test_support_html_escaped_and_marker_final(self):
        await self.state.set_state(Supports.submit)
        await self.conversation.send(text='<b>Demo</b> & test\n#id777')
        sent = self.session.calls[-1]
        self.assertEqual(sent.chat_id, GROUP_ID_CHAT)
        self.assertIn('&lt;b&gt;Demo&lt;/b&gt; &amp; test', sent.text)
        self.assertTrue(sent.text.endswith(f'\n#id{DEMO_USER.id}'))

    async def test_support_length_limit(self):
        await self.state.set_state(Supports.submit)
        await self.conversation.send(text='x'*(LIMIT_TEXT_MESSAGE+1))
        self.assertFalse(any(getattr(m,'chat_id',None) == GROUP_ID_CHAT for m in self.session.calls))

    async def test_stop_clears_support(self):
        await self.state.set_state(Supports.submit)
        await self.conversation.send(text='/stop')
        self.assertIsNone(await self.state.get_state())

    async def test_menu_clears_support(self):
        await self.state.set_state(Supports.submit)
        await self.conversation.send(text='/menu')
        self.assertIsNone(await self.state.get_state())

    def reply_source(self, bot_id=None, text=None):
        return Message(message_id=500, date=datetime.now(timezone.utc), chat=Chat(id=GROUP_ID_CHAT,type='supergroup'),
                       from_user=User(id=bot_id or self.bot.id,is_bot=True,first_name='Demo Bot'),
                       text=text or f'Demo question\n#id{DEMO_USER.id}')

    async def test_support_reply_allowed(self):
        await self.conversation.send(text='Demo reply',chat_id=GROUP_ID_CHAT,reply=self.reply_source())
        self.assertEqual(self.session.calls[-1].__api_method__, 'copyMessage')
        self.assertEqual(self.session.calls[-1].chat_id,DEMO_USER.id)

    async def test_foreign_group_reply_rejected(self):
        await self.conversation.send(text='Demo reply',chat_id=-123,reply=self.reply_source())
        self.assertEqual(self.session.calls,[])

    async def test_other_bot_reply_rejected(self):
        await self.conversation.send(text='Demo reply',chat_id=GROUP_ID_CHAT,reply=self.reply_source(bot_id=777))
        self.assertEqual(self.session.calls,[])

    async def test_malformed_reply_marker_rejected(self):
        await self.conversation.send(text='Demo reply',chat_id=GROUP_ID_CHAT,reply=self.reply_source(text='Demo #id-123'))
        self.assertEqual(self.session.calls,[])

    async def test_admin_ban_unban_new_user(self):
        admin=User(id=999,is_bot=False,first_name='Demo Admin')
        await self.conversation.send(text='/ban 404 demo',user=admin)
        self.assertTrue((await checker._check_ban(404))[0])
        await self.conversation.send(text='/unban 404',user=admin)
        self.assertFalse((await checker._check_ban(404))[0])

    async def test_non_admin_cannot_ban(self):
        await self.conversation.send(text='/ban 404')
        self.assertFalse((await checker._check_ban(404))[0])

    async def test_banned_user_blocked(self):
        await rq.ban_user_auto(DEMO_USER.id,'demo')
        await self.conversation.send(text='/catalog')
        self.assertIn('ограничен',self.session.calls[-1].text)

    async def test_expired_ban_allows_access(self):
        await rq.ban_user_auto(DEMO_USER.id,'demo')
        await rq.ban_user_man(DEMO_USER.id)
        await self.conversation.send(text='/catalog')
        self.assertIn('каталог',self.session.calls[-1].text.lower())

    async def test_three_messages_in_one_second(self):
        local=AntiSpamChecker()
        with patch('app.utils.antispam.time.monotonic',side_effect=[0,0.2,0.8]):
            self.assertFalse(await local._detect_flood(101,'demo'))
            self.assertFalse(await local._detect_flood(101,'demo'))
            self.assertTrue(await local._detect_flood(101,'demo'))

    async def test_five_messages_in_three_seconds(self):
        local=AntiSpamChecker()
        with patch('app.utils.antispam.time.monotonic',side_effect=[0,0.7,1.4,2.1,2.8]):
            for _ in range(4):self.assertFalse(await local._detect_flood(101,'demo'))
            self.assertTrue(await local._detect_flood(101,'demo'))

    async def test_warning_escalation_to_one_day_ban(self):
        await rq.set_user(404,None,None)
        for _ in range(3): await checker._handle_flood(404,'demo')
        self.assertTrue((await checker._check_ban(404))[0])
        async with async_session() as session:
            ban=await session.scalar(select(Ban).where(Ban.tg_id==404))
            self.assertGreater(ban.expires_at,datetime.now()+timedelta(hours=23))

    async def test_database_failure_denies_access(self):
        with patch('app.utils.antispam.async_session',side_effect=RuntimeError('demo')):
            with self.assertLogs('app.utils.antispam',level='ERROR'):
                self.assertTrue((await checker._check_ban(404))[0])

    async def test_support_cooldown(self):
        await self.conversation.send(text='/support')
        await self.conversation.send(text='/support')
        self.assertIn('30 секунд',self.session.calls[-1].text)

    async def test_config_requires_live_credentials(self):
        with self.assertRaises(ValueError): Settings(MODE='telegram',BOT_TOKEN='',_env_file=None)

    async def test_postgres_url_encodes_password(self):
        settings=Settings(DB_BACKEND='postgres',DB_PASS='demo@:/?#',_env_file=None)
        self.assertEqual(settings.database_url.password,'demo@:/?#')
        self.assertIn('%40',settings.database_url.render_as_string(hide_password=False))

    async def test_blank_group_settings_for_demo(self):
        config = Settings(MODE='demo', GROUP_ID_CHAT='', GROUP_ID_LEAD='', _env_file=None)
        self.assertIsNone(config.GROUP_ID_CHAT)
        self.assertIsNone(config.GROUP_ID_LEAD)

    async def test_info_button_stays_in_bot(self):
        await self.conversation.send(callback='demo_info')
        self.assertEqual(self.session.calls[-1].__api_method__, 'answerCallbackQuery')
        self.assertIn('демонстрация', self.session.calls[-1].text)

    async def test_catalog_has_no_external_destinations(self):
        import app.keyboards.catalog_keyboards as keyboards
        for data in vars(ProductTexts).values():
            if isinstance(data, dict):
                self.assertNotIn('url', data)
        keyboard = keyboards.get_product_keyboard()
        self.assertTrue(all(button.url is None for row in keyboard.inline_keyboard for button in row))

if __name__ == '__main__': unittest.main()
