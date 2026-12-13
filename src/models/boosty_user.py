from __future__ import annotations

from .base import DatabaseObjectBase
from typedefs import UserId


class BoostyUser(DatabaseObjectBase):
    user_id: UserId
    """UID подписчика + уникальный идентефикатор"""
    is_active: bool
    """Активна ли подписка?"""