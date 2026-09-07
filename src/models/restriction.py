from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from datetime import datetime
    from aiogram.types import User


@dataclass(frozen=True)
class Restriction:
    user: User
    admin: User
    reason: str | None
    date_until: datetime | None
    date_register: datetime
