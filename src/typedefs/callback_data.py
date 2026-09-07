from __future__ import annotations
from enum import Enum


class CallbackData(str, Enum):
    CANCEL: str = 'cancel'
    DO_NOTHING: str = 'do_nothing'
