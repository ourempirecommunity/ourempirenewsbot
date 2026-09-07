from __future__ import annotations
from typing import Literal
from datetime import datetime

from .config import (
    LOG_FILE_PATH,
    DEFAULT_TZ
)


def _datetime_now() -> datetime:
    return datetime.now(DEFAULT_TZ)


def start() -> None:
    with open(LOG_FILE_PATH, 'a+') as file:
        file.write(
             '\n\n===============\n'
            f'Логи от {_datetime_now()}\n'
             '===============\n\n'
        )

def record(
    text: str,
    prefix: Literal[
        'priority',
        'unexpected',
        'info'
    ] | None = None
    ) -> None:
    text_logged: str = f'[[ {_datetime_now()} ]] {prefix.upper() + '!!! ' if prefix else ''}{text}\n'
    with open(LOG_FILE_PATH, 'a') as file:
        file.write(text_logged)
    print(text_logged)