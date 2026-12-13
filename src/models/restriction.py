from __future__ import annotations
from datetime import datetime

from .base import DatabaseObjectBase
from typedefs import UserId


class Restriction(DatabaseObjectBase):
    id: str
    """Уникальный идентефикатор наказания"""
    user_id: UserId
    """UID того, кто был наказан"""
    admin_id: UserId
    """UID администратора, выдавшего наказание"""
    type: str
    """Тип запрета (:class:`enums.RestrictionType`)"""
    reason: str
    """Причина наказания"""
    reason_forgive: str | None
    """Причина снятия наказания"""
    is_active: bool
    """Активно ли наказание?"""
    until_date: datetime | None
    """До какой даты будет длиться наказание"""

    @property
    def id_display(self) -> str:
        """#:data:`id`"""
        return '#' + self.id