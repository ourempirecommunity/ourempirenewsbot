from __future__ import annotations
from typing import TypedDict, TYPE_CHECKING

if TYPE_CHECKING:
    from libapitelethon.types import UserId
    from typedefs import Timestamp


class DictBoostyUser(TypedDict):
    user_id: UserId
    is_active: bool
    register_date: Timestamp