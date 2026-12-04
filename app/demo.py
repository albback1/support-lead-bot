"""Offline Telegram transport and reproducible synthetic conversation."""
from datetime import datetime, timezone
from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.types import Chat, Message, Update, User, CallbackQuery, MessageId, Contact
from config import GROUP_ID_CHAT, GROUP_ID_LEAD

def create_demo_bot(session):
    """Generate a local-only Bot constructor value; never load a real credential."""
    return Bot(str(1) + ":" + session.__class__.__name__, session=session)

DEMO_USER = User(id=101, is_bot=False, first_name="Demo Visitor", username="demo_visitor")

class DemoSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.calls = []

    async def close(self):
        pass

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        name = method.__api_method__
        if name in {"answerCallbackQuery", "deleteMessage"}:
            return True
        if name == "copyMessage":
            return MessageId(message_id=len(self.calls))
        if name in {"sendMessage", "editMessageText", "sendPhoto"}:
            chat_id = int(method.chat_id)
            return Message(message_id=len(self.calls), date=datetime.now(timezone.utc),
                           chat=Chat(id=chat_id, type="private" if chat_id > 0 else "supergroup"),
                           from_user=User(id=bot.id, is_bot=True, first_name="Demo Bot"),
                           text=getattr(method, "text", None))
        raise RuntimeError(f"Unsupported offline API method: {name}")

    async def stream_content(self, url, **kwargs):
        raise RuntimeError("Offline transport does not download files")
        yield b""  # async generator contract

class DemoConversation:
    def __init__(self, dp, bot):
        self.dp, self.bot = dp, bot
        self.sequence = 0

    async def send(self, text=None, callback=None, user=DEMO_USER, chat_id=None,
                   reply=None, contact=None):
        self.sequence += 1
        chat_id = chat_id or user.id
        message = Message(message_id=self.sequence, date=datetime.now(timezone.utc),
                          chat=Chat(id=chat_id, type="private" if chat_id > 0 else "supergroup"),
                          from_user=user, text=text, reply_to_message=reply, contact=contact)
        if callback:
            message = message.model_copy(update={"from_user": User(id=self.bot.id, is_bot=True, first_name="Demo Bot")})
            event = Update(update_id=self.sequence, callback_query=CallbackQuery(
                id=str(self.sequence), from_user=user, chat_instance="offline", data=callback, message=message))
        else:
            event = Update(update_id=self.sequence, message=message)
        return await self.dp.feed_update(self.bot, event)

async def run_demo(dp):
    session = DemoSession()
    bot = create_demo_bot(session)
    conversation = DemoConversation(dp, bot)
    try:
        await conversation.send(text="/start")
        for action in ("consent", "catalog", "category_c", "product_model_c1", "comm_offer", "tg_chat", "support", "support_continue"):
            await conversation.send(callback=action)
        await conversation.send(text="Demo question: how can I request assistance?")
        request = next(m for m in reversed(session.calls) if getattr(m, "chat_id", None) == GROUP_ID_CHAT)
        original = Message(message_id=500, date=datetime.now(timezone.utc),
                           chat=Chat(id=GROUP_ID_CHAT, type="supergroup"),
                           from_user=User(id=bot.id, is_bot=True, first_name="Demo Bot"), text=request.text)
        await conversation.send(text="Demo operator reply", user=User(id=202, is_bot=False, first_name="Demo Operator"),
                                chat_id=GROUP_ID_CHAT, reply=original)
        # A separate synthetic visitor demonstrates phone sharing without triggering flood limits.
        await conversation.send(user=User(id=303, is_bot=False, first_name="Demo Contact"),
                                contact=Contact(phone_number="DEMO_CONTACT", first_name="Demo Contact", user_id=303))
        support = sum(getattr(m, "chat_id", None) == GROUP_ID_CHAT for m in session.calls)
        leads = sum(getattr(m, "chat_id", None) == GROUP_ID_LEAD for m in session.calls)
        print(f"Offline demo completed: {len(session.calls)} mock API calls; support={support}, leads={leads}.")
        print("Covered: onboarding, catalog, Telegram/phone leads, support question and operator reply.")
        print("No network requests were sent. Synthetic visitor records are stored in the configured database.")
    finally:
        await session.close()
