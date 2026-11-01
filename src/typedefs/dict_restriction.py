from __future__ import annotations
from typing import TypedDict, TYPE_CHECKING

if TYPE_CHECKING:
    from libapitelethon.types import UserId
    from typedefs import Timestamp
    from constants.enums import RestrictionType


class DictRestriction(TypedDict):
    id: str
    user_id: UserId
    admin_id: UserId
    type: RestrictionType
    reason: str
    reason_forgive: str
    is_active: bool
    until_date: Timestamp | None
    register_date: Timestamp