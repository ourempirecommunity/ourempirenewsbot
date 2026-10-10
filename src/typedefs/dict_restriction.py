from __future__ import annotations
from typing import TypedDict, TYPE_CHECKING

if TYPE_CHECKING:
    from typedefs import ChatId, StringRestriction


class DictRestriction(TypedDict):
    id: str
    user_id: ChatId
    admin_id: ChatId
    type: StringRestriction
    reason: str
    reason_forgive: str | None
    is_active: int
    date_until: float | None
    date_register: float