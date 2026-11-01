from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from typedefs import DictBoostyUser, DictRestriction


@dataclass(frozen=True)
class ResultDatabaseRequest:
    success: bool
    obj: DictBoostyUser | DictRestriction | None = None
    rowcount: int | None = None
    error_code: int | None = None
    error_text: str | None = None