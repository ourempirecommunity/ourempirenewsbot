from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aiogram import Bot
    from libapitelethon.integrations.aiogram.client import ApiTelethonAiogram
    from database import Database


_bot: Bot | None = None
_th: ApiTelethonAiogram | None = None
_db: Database | None = None


def set_bot(bot: Bot) -> None:
    global _bot
    _bot=bot

def set_th(th: ApiTelethonAiogram) -> None:
    global _th
    _th=th

def set_db(db: Database) -> None:
    global _db
    _db=db


def get_bot() -> Bot:
    global _bot
    if _bot is None:
        raise Exception()
    return _bot

def get_th() -> ApiTelethonAiogram:
    global _th
    if _th is None:
        raise Exception()
    return _th

def get_db() -> Database:
    global _db
    if _db is None:
        raise Exception()
    return _db