from __future__ import annotations
from typing import (
    TYPE_CHECKING,
    overload, final,
    TypeVar, Generic,
    Any, Iterable, Literal, TypeAlias
)
from dataclasses import dataclass, field

if TYPE_CHECKING:
    from aiosqlite import Connection, Row
    from typedefs import ColumnsWithParams, ColumnsList
    from models import DatabaseObjectBase

from aiosqlite import IntegrityError

from errors import (
    DatabaseBaseError,
    DatabaseIternalServerError,
    DatabaseIntegrityError,
    DatabaseBadRequestError
)


T = TypeVar('T', bound='DatabaseObjectBase')
_RowDicted: TypeAlias = dict[str, Any]


@dataclass(frozen=True)
class RepositoryBase(Generic[T]):
    _conn: Connection
    _table_name: str = field(init=False)
    _model: type[T] = field(init=False)

    @staticmethod
    @final
    def _escape_dict_keys(d: ColumnsWithParams) -> list[str]:
        """
        Экранирует ключи словаря, также подставляя sql placeholders.

        :return: Пример:
            `{'user_id': 123, 'register_date': 456.78}` -> `['"user_id" = ?', '"register_date" = ?']`
        """
        return [f'"{k}" = ?' for k in d.keys()]

    @staticmethod
    @final
    def _escape_list(l: ColumnsList) -> ColumnsList:
        """
        Экранирует список.

        :return: Пример:
            `['user_id', 'register_date']` -> `['"user_id"', '"register_date"']`
        """
        return [f'"{v}"' for v in l]

    @staticmethod
    @final
    def _do_returning(do_returning: bool) -> str:
        """
        Возвращает готовую строку

        :return ' RETURNING }*': Если *do_returning* равен `True`.
        :return '': Если *do_returning* равен `False`.
        """
        return ' RETURNING *' if do_returning else ''

    @overload
    def _rows_validate(self, rows: list[Row], *, to_model: Literal[True]) -> list[T]: ...

    @overload
    def _rows_validate(self, rows: list[Row], *, to_model: Literal[False]) -> list[_RowDicted]: ...

    @final
    def _rows_validate(self, rows: list[Row], *, to_model: bool) -> list[T] | list[_RowDicted]:
        """
        Преобразует сырой результат sql-запроса (:meth:`aiosqlite.Cursor.fetchall`) в удобные для использования данные.

        :param bool to_model: Преобразовать *rows* в список :data:`_model`?
        :return list[:data:`_model`]: Если *to_model* равен `True`, то вернёт список моделей (:meth:`pydantic.BaseModel.model_validate`).
        :return list[:data:`_RowDicted`]: Иначе список словарей, где каждый ключ это точно строка.
        """
        if to_model:
            return [self._model.model_validate(dict(v)) for v in rows]
        return [dict(v) for v in rows]


    @overload
    async def execute(
        self,
        *,
        do_returning: Literal[False],
        do_model_validating: bool,
        force: bool = False,
        sql: str,
        parameters: Iterable[Any] | None = None
    ) -> int: ...

    @overload
    async def execute(
        self,
        *,
        do_returning: Literal[True],
        do_model_validating: Literal[False],
        force: bool = False,
        sql: str,
        parameters: Iterable[Any] | None = None
    ) -> list[_RowDicted]: ...

    @overload
    async def execute(
        self,
        *,
        do_returning: Literal[True],
        do_model_validating: Literal[True],
        force: bool = False,
        sql: str,
        parameters: Iterable[Any] | None = None
    ) -> list[T]: ...

    # FIXME
    # Методы _insert, _select, _update, _delete жалуются:
    # "No overload variant of "execute" of "RepositoryBase" matches argument types "bool", "bool", "str", "tuple[Any, ...]" (mypy: call-overload)"
    # Нужно пофиксить аннотацию.

    @final
    async def execute(
        self,
        *,
        do_returning: bool,
        do_model_validating: bool, 
        force: bool = False,
        sql: str,
        parameters: Iterable[Any] | None = None,
    ) -> list[_RowDicted] | list[T] | int:
        """
        Функция для воспроизведения SQL запроса.

        Запрос должен содержать в себе ключевое слово `TableName`, вместо которого будет подставляться реальное название таблицы (:data:`_table_name`).
        Например `SELECT * FROM TableName` внутри этой функции преобразуется в `SELECT * FROM example_table`.

        :param bool do_returning: Вернуть результат :meth:`aiosqlite.Cursor.fetchall`?
        :param bool do_model_validating: Вернуть в результате список :data:`_model`, а не :data:`_RowDicted`? `SELECT/RETURNING *` в таком случае обязателен.
        :param bool = False force: Принудительный запрос. Отправится, даже если в нём нет ключевого слова `TableName`.
        :param str sql: SQL-запрос.
        :param Iterable[Any] | None = None parameters: Значения которые нужно подставить в sql-плейсхолдеры (?, ?, ?, ...) в *sql*.
        :return int: Если *do_returning* равен `False` - возвращает количество затронутых записей :data:`aiosqlite.Cursor.rowcount`.
        :return list[:data:`_RowDicted`]: Если *do_model_validating* равен `False`.
        :return list[:data:`_model`]: Если *do_model_validating* равен `True`.
        :raise ValueError: Если запрос не принудительный и в нём не уточнено название таблицы.
        """
        if not force and not 'TableName' in sql:
            raise ValueError('В SQL запросе не уточнено название таблицы')
        elif force:
            print('Делать принудительные SQL запросы не рекомендуется')
            # TODO заменить print на logging warn

        sql = sql.replace('TableName', self._table_name)
        sql = sql.rstrip(';'); sql += ';'

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(sql, parameters)

                rows: list[Row] = []
                if do_returning:
                    rows = list(await cur.fetchall())

                await self._conn.commit()
                if do_returning and do_model_validating:
                    return self._rows_validate(rows, to_model=True)
                result: list[_RowDicted] | int = self._rows_validate(rows, to_model=False) if do_returning else cur.rowcount
                return result

        except IntegrityError:
            await self._conn.rollback()
            raise DatabaseIntegrityError()

        except Exception:
            await self._conn.rollback()
            raise DatabaseIternalServerError()


    @overload
    async def _insert(
        self,
        *,
        columns_values: ColumnsWithParams,
        do_returning: Literal[False]
    ) -> int: ...

    @overload
    async def _insert(
        self,
        *,
        columns_values: ColumnsWithParams,
        do_returning: Literal[True]
    ) -> list[T]: ...

    @final
    async def _insert(
        self,
        *,
        columns_values: ColumnsWithParams,
        do_returning: bool
    ) -> list[T] | int:
        """
        :param ColumnsWithParams columns_values: `INSERT INTO <...> ("key", "key", ...) VALUES (?, ?, ...)`
        :param bool do_returning: `RETURNING *` если `True`, иначе без возврата.
        :return list[:data:`_model`]: Список новых записей.
        :return int: Если *do_returning* равен `False` - возвращает количество затронутых записей :data:`aiosqlite.Cursor.rowcount`.
        """
        if not columns_values: raise DatabaseBadRequestError()

        sql: str = 'INSERT INTO TableName ({values}) VALUES {placeholders}{returning}'.format(
            values=', '.join(self._escape_list(columns_values.keys())),
            placeholders=', '.join(['?'] * len(columns_values.keys())),
            returning=self._do_returning(do_returning)
        )
        parameters = tuple(columns_values.values())

        try:
            result = await self.execute(
                do_returning=True if do_returning else False,
                do_model_validating=True,
                sql=sql,
                parameters=parameters
            )
        except DatabaseBaseError:
            raise
        else:
            return result


    @overload
    async def _select(
        self,
        *,
        columns_select: None,
        columns_where: ColumnsWithParams,
    ) -> list[T]: ...

    @overload
    async def _select(
        self,
        *,
        columns_select: ColumnsList,
        columns_where: ColumnsWithParams,
    ) -> list[_RowDicted]: ...

    @final
    async def _select(
        self,
        *,
        columns_select: ColumnsList | None,
        columns_where: ColumnsWithParams
    ) -> list[_RowDicted] | list[T]:
        """
        :param ColumnsList | None columns_select: `SELECT ("key", "key", ...)`
        :param ColumnsWithParams columns_where: `WHERE "key" = ? AND "key" = ? AND ...`
        :return: Список найденных записей.
        """
        sql: str = 'SELECT {select} FROM TableName{where}'.format(
            select='*' if not columns_select else ', '.join(self._escape_list(columns_select)),
            where='' if not columns_where else ' WHERE ' + ' AND '.join(self._escape_dict_keys(columns_where))
        )
        parameters = tuple(columns_where.values())
        do_model_validating: bool = True if columns_select is None or not columns_select else False

        try:
            result = await self.execute(
                do_returning=True,
                do_model_validating=do_model_validating,
                sql=sql,
                parameters=parameters
            )
        except DatabaseBaseError:
            raise
        else:
            return result # type: ignore[reportReturnType] # do_returning=True в execute никогда не вернёт int


    @overload
    async def _update(
        self,
        *,
        columns_set: ColumnsWithParams,
        columns_where: ColumnsWithParams,
        do_returning: Literal[False],
    ) -> int: ...

    @overload
    async def _update(
        self,
        *,
        columns_set: ColumnsWithParams,
        columns_where: ColumnsWithParams,
        do_returning: Literal[True],
    ) -> list[T]: ...

    @final
    async def _update(
        self,
        *,
        columns_set: ColumnsWithParams,
        columns_where: ColumnsWithParams,
        do_returning: bool,
    ) -> list[T] | int:
        """
        :param ColumnsWithParams columns_set: `SET "key" = ?, "key" = ?, ...`
        :param ColumnsWithParams columns_where: `WHERE "key" = ? AND "key" = ? AND ...`
        :param bool do_returning: `RETURNING *` если `True`, иначе без возврата.
        :return list[:data:`_model`]: Список обновлённых записей.
        :return int: Если *do_returning* равен `False` - возвращает количество затронутых записей :data:`aiosqlite.Cursor.rowcount`.
        """
        if not columns_set: raise DatabaseBadRequestError()

        sql: str = 'UPDATE TableName SET {set}{where}{returning}'.format(
            set=', '.join(self._escape_dict_keys(columns_set)),
            where='' if not columns_where else ' WHERE ' + ' AND '.join(self._escape_dict_keys(columns_where)),
            returning=self._do_returning(do_returning)
        )
        parameters = list(columns_set.values()) + list(columns_where.values())

        try:
            result = await self.execute(
                do_returning=do_returning,
                do_model_validating=True,
                sql=sql,
                parameters=parameters
            )
        except DatabaseBaseError:
            raise
        else:
            return result


    @overload
    async def _delete(
        self,
        *,
        columns_where: ColumnsWithParams,
        do_returning: Literal[False]
    ) -> int: ...

    @overload
    async def _delete(
        self,
        *,
        columns_where: ColumnsWithParams,
        do_returning: Literal[True]
    ) -> list[T]: ...

    @final
    async def _delete(
        self,
        *,
        columns_where: ColumnsWithParams,
        do_returning: bool
    ) -> list[T] | int:
        """
        :param ColumnsWithParams columns_where: `WHERE "key" = ? AND "key" = ? AND ...`
        :param bool do_returning: `RETURNING *` если `True`, иначе без возврата.
        :return list[:data:`_model`]: Список удалённых записей.
        :return int: Если *do_returning* равен `False` - возвращает количество затронутых записей :data:`aiosqlite.Cursor.rowcount`.
        """
        if not columns_where: raise DatabaseBadRequestError()

        sql: str = 'DELETE FROM TableName WHERE {where}{returning}'.format(
            where=' AND '.join(self._escape_dict_keys(columns_where)),
            returning=self._do_returning(do_returning)
        )
        parameters = tuple(columns_where.values())

        try:
            result = await self.execute(
                do_returning=do_returning,
                do_model_validating=True,
                sql=sql,
                parameters=parameters
            )
        except DatabaseBaseError:
            raise
        else:
            return result



    @overload
    async def insert(
        self,
        *,
        do_returning: Literal[False],
        **columns_values: Any
    ) -> int: ...

    @overload
    async def insert(
        self,
        *,
        do_returning: Literal[True],
        **columns_values: Any
    ) -> list[T]: ...

    async def insert(
        self,
        *,
        do_returning: bool,
        **columns_values: Any
    ) -> list[T] | int:
        """
        :param bool do_returning: Вернуть список вставленных моделей?
        :param ** columns_values: Данные, которые нужно вставить: "ключ = параметр,...".
        :return list[:data:`_model`]: Список новых записей.
        :return int: Если *do_returning* равен `False` - возвращает количество затронутых записей :data:`aiosqlite.Cursor.rowcount`.
        """
        try:
            result = await self._insert(
                columns_values=columns_values,
                do_returning=do_returning
            )
        except DatabaseBaseError:
            raise
        else:
            return result


    @overload
    async def read(
        self,
        **columns_where: Any,
    ) -> T | None: ...

    @overload
    async def read(
        self,
        *columns_select: str,
        **columns_where: Any,
    ) -> _RowDicted | None: ...

    async def read(
        self,
        *columns_select: str,
        **columns_where: Any
    ) -> _RowDicted | T | None:
        """
        :param * columns_select: Колонки, которые нужно выбрать. Можно ничего не передать, и тогда будут выбраны все.
        :param ** columns_where: Параметры для поиска: "ключ = значение,...".
        :return :data:`_RowDicted`: Запрошенные колонки (если передан *columns_select*).
        :return :data:`_model`: Найденная запись.
        """
        try:
            result = await self._select(
                columns_select=columns_select,
                columns_where=columns_where
            )
        except DatabaseBaseError:
            raise
        else:
            if result:
                return result[-1] # Последняя запись (самая новая)
            else:
                return None


    @overload
    async def readall(
        self,
        **columns_where: Any,
    ) -> list[T]: ...

    @overload
    async def readall(
        self,
        *columns_select: str,
        **columns_where: Any,
    ) -> list[_RowDicted]: ...

    async def readall(
        self,
        *columns_select: str,
        **columns_where: Any
    ) -> list[_RowDicted] | list[T]:
        """
        :param * columns_select: Колонки, которые нужно выбрать. Можно ничего не передать, и тогда будут выбраны все.
        :param ** columns_where: Параметры для поиска: "ключ = значение,...".
        :return list[:data:`_RowDicted`]: Список записей с запрошенными колонками (если передан *columns_select*).
        :return list[:data:`_model`]: Найденные записи.
        """
        try:
            result = await self._select(
                columns_select=columns_select,
                columns_where=columns_where
            )
        except DatabaseBaseError:
            raise
        else:
            return result


    @overload
    async def update(
        self,
        columns_where: ColumnsWithParams,
        *,
        do_returning: Literal[False],
        **columns_set: Any
    ) -> int: ...

    @overload
    async def update(
        self,
        columns_where: ColumnsWithParams,
        *,
        do_returning: Literal[True],
        **columns_set: Any
    ) -> list[T]: ...

    async def update(
        self,
        columns_where: ColumnsWithParams,
        *,
        do_returning: bool,
        **columns_set: Any
    ) -> list[T] | int:
        """
        :param bool do_returning: Вернуть список обновлённых моделей?
        :param ColumnsWithParams columns_where: Параметры для поиска: "ключ = значение,...".
        :param ** columns_set: Данные, которые нужно обновить: "ключ = параметр,...".
        :return list[:data:`_model`]: Список обновлённых записей.
        :return int: Если *do_returning* равен `False` - возвращает количество затронутых записей :data:`aiosqlite.Cursor.rowcount`.
        """
        try:
            result = await self._update(
                columns_set=columns_set,
                columns_where=columns_where,
                do_returning=do_returning
            )
        except DatabaseBaseError:
            raise
        else:
            return result


    @overload
    async def delete(
        self,
        *,
        do_returning: Literal[False],
        **columns_where: Any
    ) -> int: ...

    @overload
    async def delete(
        self,
        *,
        do_returning: Literal[True],
        **columns_where: Any
    ) -> list[T]: ...

    async def delete(
        self,
        *,
        do_returning: bool,
        **columns_where: Any
    ) -> list[T] | int:
        """
        :param bool do_returning: Вернуть список удалённых моделей?
        :param ** columns_where: Параметры для поиска: "ключ = значение,...".
        :return list[:data:`_model`]: Список удалённых записей.
        :return int: Если *do_returning* равен `False` - возвращает количество затронутых записей :data:`aiosqlite.Cursor.rowcount`.
        """
        try:
            result = await self._delete(
                columns_where=columns_where,
                do_returning=do_returning
            )
        except DatabaseBaseError:
            raise
        else:
            return result