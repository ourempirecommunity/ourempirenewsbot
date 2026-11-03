from __future__ import annotations
from typing import TYPE_CHECKING, Any
from dataclasses import dataclass


@dataclass(frozen=True)
class ResultDatabaseRequest:
    success: bool
    obj: Any | None = None
    rowcount: int | None = None
    error_code: int | None = None
    error_text: str | None = None