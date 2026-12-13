from __future__ import annotations


class NishkaBaseError(Exception):
    def __init__(self, *args):
        super().__init__(*args)


class ConfigError(NishkaBaseError):
    def __init__(self, message: str):
        super().__init__('Ошибка в конфиге (src/config.py) - ' + message)


class DatabaseBaseError(NishkaBaseError):
    code: int = 500
    text: str = 'Непредвиденная ошибка'

    def __init__(self, code: int = 500, text: str = 'Непредвиденная ошибка'):
        super().__init__(f'База данных: {code} {text}')

class DatabaseIternalServerError(DatabaseBaseError):
    def __init__(self):
        super().__init__()

class DatabaseIntegrityError(DatabaseBaseError):
    def __init__(self):
        super().__init__(
            code=409,
            text='Запись с таким ID уже существует'
        )

# class DatabaseNotFoundError(DatabaseBaseError):
#     def __init__(self):
#         super().__init__(
#             code=404,
#             text='Запись(и) не найдена'
#         )

class DatabaseBadRequestError(DatabaseBaseError):
    def __init__(self):
        super().__init__(
            code=400,
            text='Не переданы нужные параметры'
        )