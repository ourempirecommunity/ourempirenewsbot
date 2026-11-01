from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass
from datetime import datetime

if TYPE_CHECKING:
    from libapitelethon.types import UserId


@dataclass(frozen=True)
class BoostyUser:
    user_id: UserId
    is_active: bool
    register_date: datetime