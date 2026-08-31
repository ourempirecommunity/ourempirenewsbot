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

# class BoostyUser:
#     """
#     Класс таблицы :code:`boosty_users`.
#     """

#     user: User
#     """Аиограмный класс пользователя (:class:`aiogram.types.User`)"""
#     is_active: bool
#     """Активна ли подписка"""
#     date_register: datetime
#     """Дата первого появления в премиум чате (:data:`config.PREMIUM_CHAT_ID`)"""

#     def __init__(
#         self,
#         user: User,
#         date_register: float,
#         is_active: int = 1,
#     ) -> None:
#         self.user=user
#         self.is_active=bool(is_active)
#         self.date_register=datetime.fromtimestamp(date_register)
