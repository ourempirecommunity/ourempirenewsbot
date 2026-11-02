from __future__ import annotations

from dtos import ResultDatabaseRequest


INTERNAL_SERVER_ERROR = ResultDatabaseRequest(
    success=False,
    error_code=500,
    error_text='Непредвиденная ошибка на стороне базы данных'
)

INTEGRITY_ERROR = ResultDatabaseRequest(
    success=False,
    error_code=409,
    error_text='Запись с таким ID уже существует'
)

NOT_FOUND = ResultDatabaseRequest(
    success=False,
    error_code=404,
    error_text='Запись не найдена'
)

BAD_REQUEST = ResultDatabaseRequest(
    success=False,
    error_code=400,
    error_text='Не указаны нужные параметры'
)