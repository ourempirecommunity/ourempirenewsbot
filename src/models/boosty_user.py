from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime
from dataclasses import dataclass

if TYPE_CHECKING:
    from aiogram.types import User


@dataclass(frozen=True)
class BoostyUser:
    user: User
    date_register: datetime
    is_active: bool = True
