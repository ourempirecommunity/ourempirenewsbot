from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from aiogram.types import Chat


@dataclass(frozen=True)
class FanChat:
    chat: Chat
    code_name: str
    emoji: str