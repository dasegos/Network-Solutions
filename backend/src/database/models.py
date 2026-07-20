# Side imports
from enum import Enum
from sqlalchemy import String, DateTime, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, validates
from datetime import datetime, timezone
from typing import Annotated


intpk = Annotated[int, mapped_column(primary_key=True)]


class Status(int, Enum):
    NEW         = 0
    IN_PROGRESS = 1
    DONE        = 2


class Priority(int, Enum):
    LOW    = 0
    NORMAL = 1
    HIGH   = 2


class Base(DeclarativeBase):
    pass


class Request(Base):
    __tablename__ = 'requests'
    
    id          : Mapped[intpk]
    title       : Mapped[str]      = mapped_column(String, nullable=False)
    description : Mapped[str]      = mapped_column(String(1000), nullable=True)
    status      : Mapped[Status]   = mapped_column(default=Status.NEW, server_default=text("'NEW'"))
    priority    : Mapped[Priority] = mapped_column(default=Priority.NORMAL, server_default=text("'NORMAL'"))
    created_at  : Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at  : Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    @validates('title')
    def validate_titlw(self, key, value):
        if not(3 <= len(value) <= 120):
            raise ValueError('The string length must be between 3 and 120 characters.')
        return value
    
