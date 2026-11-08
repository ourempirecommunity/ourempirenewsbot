from __future__ import annotations
from typing import TYPE_CHECKING, Iterable, ClassVar
from dataclasses import dataclass

if TYPE_CHECKING:
    from aiosqlite import Connection, Row
    from typedefs import ColumnsWithParams, ColumnsList

from aiosqlite import IntegrityError

from dtos import ResultDatabaseRequest
from constants.database import INTERNAL_SERVER_ERROR, NOT_FOUND, BAD_REQUEST, INTEGRITY_ERROR


@dataclass(frozen=True)
class RepositoryBase:
    _conn: Connection
    _table_name: ClassVar[str]

    @staticmethod
    def _escape_dict_keys(d: ColumnsWithParams) -> list[str]:
        """
        Экранирует ключи словаря, также подставляя sql placeholders.

        Пример:
        :code:`{'user_id': 123, 'register_date': 456.78}` -> :code:`['"user_id" = ?', '"register_date" = ?']`
        """
        return [f'"{k}" = ?' for k in d.keys()]

    @staticmethod
    def _escape_list(l: ColumnsList) -> ColumnsList:
        """
        Экранирует список.

        Пример:
        :code:`['user_id', 'register_date']` -> :code:`['"user_id"', '"register_date"']`
        """
        return [f'"{v}"' for v in l]

    @staticmethod
    def _result_db_request(rows: Iterable[Row] | None) -> list[ResultDatabaseRequest]:
        """
        :return:
        :code:`[ResultDatabaseRequest(success=True)]`, если *rows* равен :code:`None`.
        Иначе :code:`[ResultDatabaseRequest(success=True, obj=v) for v in rows]`.
        """
        if rows:
            return [ResultDatabaseRequest(success=True, obj=v) for v in rows]
        return [ResultDatabaseRequest(success=True)]

    @staticmethod
    def _format_columns_returning(columns_returning: ColumnsList | None) -> str:
        """
        Преобразовывает список с названиями колонок в ready-to-use строку для SQL-запроса.

        Пример:
        ```
        sql_returning: str = self._format_columns_returning(columns_returning)
        sql: str = f'...{sql_returning}'
        ```
        """
        sql_returning: str = ''

        if columns_returning is None: pass
        elif not columns_returning: sql_returning = ' RETURNING *'
        else: sql_returning = ' RETURNING ' + ', '.join(RepositoryBase._escape_list(columns_returning))

        return sql_returning


    async def _insert(
        self,
        columns_values: ColumnsWithParams,
        columns_returning: ColumnsList | None
    ) -> list[ResultDatabaseRequest]:
        """
        ```
        INSERT INTO {table_name} ({columns_values})
        VALUES ({'?' * len(columns_values)})
        RETURNING {columns_returning}
        ```

        :param ColumnsWithParams columns_values: :code:`INSERT INTO {table_name} ({columns_values})`
        :param ColumnsList | None columns_returning: :code:`RETURNING {columns_returning}`
        """
        if not columns_values: return [BAD_REQUEST]

        sql_values: str = ', '.join(self._escape_list(columns_values.keys()))
        placeholders: str = ', '.join('?' for _ in columns_values.keys())
        sql_returning: str = self._format_columns_returning(columns_returning)
        sql: str = f'INSERT INTO {self._table_name} ({sql_values}) VALUES ({placeholders}){sql_returning}'
        parameters = tuple(columns_values.values())

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(sql, parameters)

                result: Iterable[Row] | None = None
                if sql_returning:
                    result = await cur.fetchall()
                    if not result:
                        await self._conn.rollback()
                        return [NOT_FOUND]

                await self._conn.commit()
                return self._result_db_request(result)

        except IntegrityError:
            await self._conn.rollback()
            return [INTEGRITY_ERROR]
        except Exception:
            await self._conn.rollback()
            return [INTERNAL_SERVER_ERROR]

    async def _select(
        self,
        columns_select: ColumnsList | None,
        columns_where: ColumnsWithParams
    ) -> list[ResultDatabaseRequest]:
        """
        ```
        SELECT {columns_select}
        FROM {self._table_name}
        WHERE {columns_where}
        ```

        :param ColumnsList | None columns_select: :code:`SELECT {columns_select}`. Если :code:`None`, то превратится в "*".
        :param ColumnsWithParams columns_where: :code:`WHERE {columns_where}`
        """
        if (columns_select is not None and not columns_select) or not columns_where: return [BAD_REQUEST]

        sql_select: str = '*' if columns_select is None else ', '.join(self._escape_list(columns_select))
        sql_where: str = ' AND '.join(self._escape_dict_keys(columns_where))
        sql: str = f'SELECT {sql_select} FROM {self._table_name} WHERE {sql_where}'
        parameters = tuple(columns_where.values())

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(sql, parameters)

                result = await cur.fetchall()
                if not result:
                    return [NOT_FOUND]

                return self._result_db_request(result)

        except Exception:
            return [INTERNAL_SERVER_ERROR]

    async def _update(
        self,
        columns_set: ColumnsWithParams,
        columns_where: ColumnsWithParams,
        columns_returning: ColumnsList | None
    ) -> list[ResultDatabaseRequest]:
        """
        ```
        UPDATE {self._table_name}
        SET {columns_set}
        WHERE {columns_where}
        RETURNING {columns_returning}
        ```

        :param ColumnsWithParams columns_set: :code:`SET {columns_set}`
        :param ColumnsWithParams columns_where: :code:`WHERE {columns_where}`
        :param ColumnsList | None columns_returning: :code:`RETURNING {columns_returning}`
        """
        if not columns_set or not columns_where: return [BAD_REQUEST]

        sql_set: str = ', '.join(self._escape_dict_keys(columns_set))
        sql_where: str = ' AND '.join(self._escape_dict_keys(columns_where))
        sql_returning: str = self._format_columns_returning(columns_returning)
        sql: str = f'UPDATE {self._table_name} SET {sql_set} WHERE {sql_where}{sql_returning}'
        parameters = list(columns_set.values()) + list(columns_where.values())

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(sql, parameters)

                result: Iterable[Row] | None = None
                if sql_returning:
                    result = await cur.fetchall()
                    if not result:
                        await self._conn.rollback()
                        return [NOT_FOUND]

                await self._conn.commit()
                return self._result_db_request(result)

        except IntegrityError:
            await self._conn.rollback()
            return [INTEGRITY_ERROR]
        except Exception:
            await self._conn.rollback()
            return [INTERNAL_SERVER_ERROR]

    async def _delete(
        self,
        columns_where: ColumnsWithParams,
        columns_returning: ColumnsList | None
    ) -> list[ResultDatabaseRequest]:
        """
        ```
        DELETE FROM {table_name}
        WHERE {columns_where}
        RETURNING {columns_returning}
        ```

        :param ColumnsWithParams columns_where: :code:`WHERE {columns_where}`
        :param ColumnsList | None columns_returning: :code:`RETURNING {columns_returning}`
        """
        if not columns_where: return [BAD_REQUEST]

        sql_where: str = ' AND '.join(self._escape_dict_keys(columns_where))
        sql_returning: str = self._format_columns_returning(columns_returning)
        sql: str = f'DELETE FROM {self._table_name} WHERE {sql_where}{sql_returning}'
        parameters = tuple(columns_where.values())

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(sql, parameters)

                result: Iterable[Row] | None = None
                if sql_returning:
                    result = await cur.fetchall()
                    if not result:
                        await self._conn.rollback()
                        return [NOT_FOUND]

                await self._conn.commit()
                return self._result_db_request(result)

        except Exception:
            await self._conn.rollback()
            return [INTERNAL_SERVER_ERROR]


    async def insert(
        self,
        columns_returning: ColumnsList | None = None,
        **columns_values
    ) -> ResultDatabaseRequest | list[ResultDatabaseRequest]:
        """
        ```
        INSERT INTO {table_name} ({columns_values})
        VALUES ({'?' * len(columns_values)})
        RETURNING {columns_returning}
        ```

        :param ColumnsList | None = None columns_returning: :code:`RETURNING {columns_returning}`
        :param dict[str] columns_values: :code:`INSERT INTO {table_name} ({columns_values})`
        :return ResultDatabaseRequest: Если *columns_returning* равен :code:`None`.
        """
        result = await self._insert(
            columns_values=columns_values,
            columns_returning=columns_returning
        )

        if columns_returning is None:
            return result[-1]
        return result

    async def read(
        self,
        columns_select: ColumnsList | None,
        **columns_where
    ) -> ResultDatabaseRequest:
        """
        ```
        SELECT {columns_select}
        FROM {self._table_name}
        WHERE {columns_where}
        ```

        :param ColumnsList | None columns_select: :code:`SELECT {columns_select}`. Если :code:`None`, то превратится в "*".
        :param dict[str] **columns_where: :code:`WHERE {columns_where}`
        """
        result = await self._select(
            columns_select=columns_select,
            columns_where=columns_where
        )
        return result[-1]

    async def readall(
        self,
        columns_select: ColumnsList | None,
        **columns_where
    ) -> list[ResultDatabaseRequest]:
        """
        ```
        SELECT {columns_select}
        FROM {self._table_name}
        WHERE {columns_where}
        ```

        :param ColumnsList | None columns_select: :code:`SELECT {columns_select}`. Если :code:`None`, то превратится в "*".
        :param dict[str] **columns_where: :code:`WHERE {columns_where}`
        """
        return await self._select(
            columns_select=columns_select,
            columns_where=columns_where
        )

    async def update(
        self,
        columns_where: ColumnsWithParams,
        columns_returning: ColumnsList | None = None,
        **columns_set
    ) -> ResultDatabaseRequest | list[ResultDatabaseRequest]:
        """
        ```
        UPDATE {self._table_name}
        SET {columns_set}
        WHERE {columns_where}
        RETURNING {columns_returning}
        ```

        :param ColumnsWithParams columns_where: :code:`WHERE {columns_where}`
        :param ColumnsList | None = None columns_returning: :code:`RETURNING {columns_returning}`
        :param dict[str] **columns_set: :code:`SET {columns_set}`
        :return ResultDatabaseRequest: Если *columns_returning* равен :code:`None`.
        """
        result = await self._update(
            columns_set=columns_set,
            columns_where=columns_where,
            columns_returning=columns_returning
        )

        if columns_returning is None:
            return result[-1]
        return result

    async def delete(
        self,
        columns_returning: ColumnsList | None = None,
        **columns_where
    ) -> ResultDatabaseRequest | list[ResultDatabaseRequest]:
        """
        ```
        DELETE FROM {table_name}
        WHERE {columns_where}
        RETURNING {columns_returning}
        ```

        :param ColumnsList | None = None columns_returning: :code:`RETURNING {columns_returning}`
        :param dict[str] columns_where: :code:`WHERE {columns_where}`
        :return ResultDatabaseRequest: Если *columns_returning* равен :code:`None`.
        """
        result = await self._delete(
            columns_where=columns_where,
            columns_returning=columns_returning
        )

        if columns_returning is None:
            return result[-1]
        return result