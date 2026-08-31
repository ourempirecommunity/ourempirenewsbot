from datetime import datetime
from typing import Literal

from config import LOG_FILE_PATH, DEFAULT_TZ


def startup() -> None:
    with open(LOG_FILE_PATH, 'a') as file:
        file.write(
             '\n\n===============\n'
            f'Логи от {str(datetime.now(DEFAULT_TZ))}\n'
             '===============\n\n'
        )
        print('Logging started')

def record(text: str, prefix: Literal['priority', 'unexpected', 'info'] | None = None) -> None:
    text_logged: str = f'[[ {str(datetime.now(DEFAULT_TZ))} ]] {prefix.upper() + '!!! ' if prefix else ''}{text}\n'
    with open(LOG_FILE_PATH, 'a') as file:
        file.write(text_logged)
    print(text_logged)