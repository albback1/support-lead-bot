from datetime import datetime
from sqlalchemy import BigInteger, Boolean, DateTime,  ForeignKey, func, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import Optional
from .database import Base

class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(220), nullable=True)
    full_name: Mapped[Optional[str]] = mapped_column(String(220), nullable=True)
    message_count: Mapped[int] = mapped_column(Integer, default=0)
    last_message_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    warnings_count: Mapped[int] = mapped_column(Integer, default=0)
    
    bans: Mapped[list["Ban"]] = relationship(
        "Ban", 
        back_populates="user", 
        cascade="all, delete-orphan",
        lazy="selectin"
    )


class Ban(Base):
    __tablename__ = 'ban_list'

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('users.tg_id', ondelete='CASCADE'))
    reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    banned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_permanent: Mapped[bool] = mapped_column(Boolean, default=False)
    banned_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    
    user: Mapped["User"] = relationship("User", back_populates="bans", lazy="selectin")

class TempBlock:
    def __init__(self):
        self.blocks: dict[int, datetime] = {}
    
    def add(self, user_id: int, duration_minutes: int = 5):
        from datetime import datetime, timedelta
        self.blocks[user_id] = datetime.now() + timedelta(minutes=duration_minutes)
    
    def is_blocked(self, user_id: int) -> bool:
        from datetime import datetime
        if user_id not in self.blocks:
            return False
        
        if datetime.now() > self.blocks[user_id]:
            del self.blocks[user_id]
            return False
        
        return True
