from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from datetime import datetime
    from aiogram.types import User
    from constants.enums import RestrictionType


@dataclass(frozen=True)
class Restriction:
    id: str
    user: User
    admin: User
    type: RestrictionType
    reason: str
    reason_forgive: str | None
    is_active: bool
    until_date: datetime | None
    register_date: datetime