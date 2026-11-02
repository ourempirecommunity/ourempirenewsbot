from __future__ import annotations
from typing import TYPE_CHECKING, Literal, Iterable
from dataclasses import dataclass

if TYPE_CHECKING:
    from aiosqlite import Connection, Row
    from typedefs import ColumnsWithParams, ColumnsList

from dtos import ResultDatabaseRequest
from constants.database import INTERNAL_SERVER_ERROR, NOT_FOUND, BAD_REQUEST


@dataclass(frozen=True)
class RepositoryBase:
    _conn: Connection
    _table_name: str

    # def __init__(self, conn: Connection, table_name: str) -> None:
    #     self._conn=conn
    #     self._table_name=table_name

    @staticmethod
    def _escape_dict_keys(d: dict) -> list[str]:
        return [f'"{k}" = ?' for k in d.keys()]

    @staticmethod
    def _escape_list(l: list) -> list[str]:
        return [f'"{v}"' for v in l]

    @staticmethod
    def _list_result_db_request(result: Iterable[Row]) -> list[ResultDatabaseRequest]:
        return [ResultDatabaseRequest(success=True, obj=v) for v in result]


    async def _select(
        self,
        columns_select: ColumnsList | None,
        columns_where: ColumnsWithParams,
        fetch: Literal['fetchone', 'fetchall']
    ) -> list[ResultDatabaseRequest]:
        """
        ```
        SELECT {columns_select}
        FROM {self._table_name}
        WHERE {columns_where}
        ```

        :param ColumnsList | None columns_select: :code:`SELECT {columns_select}`. Если :code:`None`, то превратится в "*".
        :param ColumnsWithParams columns_where: :code:`WHERE {columns_where}`
        :param Liretal['fetchone', 'fetchall'] fetch: Fetch method.
        """
        if (columns_select is not None and not columns_select) or not columns_where: return [BAD_REQUEST]

        sql_select: str = '*' if columns_select is None else ', '.join(self._escape_list(columns_select))
        sql_where: str = ' AND '.join(self._escape_dict_keys(columns_where))
        sql: str = f'SELECT {sql_select} FROM {self._table_name} WHERE {sql_where}'
        parameters: ColumnsList = tuple(columns_where.values())

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(sql, parameters)

                result: Row | Iterable[Row] | None = None
                if fetch == 'fetchall': result = await cur.fetchall()
                else: result = await cur.fetchone()

                if result is None or not result: return [NOT_FOUND]

                if fetch == 'fetchall':
                    return self._list_result_db_request(result)
                return [ResultDatabaseRequest(success=True, obj=result)]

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

        sql_returning: str = ''
        if columns_returning is None: pass
        elif not columns_returning: sql_returning = ' RETURNING *'
        else: sql_returning = ' RETURNING ' + ', '.join(self._escape_list(columns_returning))

        sql: str = f'UPDATE {self._table_name} SET {sql_set} WHERE {sql_where}{sql_returning}'
        parameters: ColumnsList = list(columns_set.values()) + list(columns_where.values())

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(sql, parameters)

                result = None
                if sql_returning:
                    # Если есть запрос на возвращение данных, то
                    # возврат всегда будет списком, ибо это легче всего,
                    # чем считать кол-во изменённых записей.
                    # А чтобы с функцией было легче работать,
                    # она в целом всегда будет возвращать список,
                    # даже если гарантированно известно, что в нём будет один элемент.
                    result = await cur.fetchall()
                    if not result:
                        await self._conn.rollback()
                        return [NOT_FOUND]

                await self._conn.commit()
                if sql_returning:
                    return self._list_result_db_request(result)
                return [ResultDatabaseRequest(success=True)]

        except Exception:
            await self._conn.rollback()
            return [INTERNAL_SERVER_ERROR]


    async def read(self, columns_select: ColumnsList | None, **columns_where) -> ResultDatabaseRequest:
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
            columns_where=columns_where,
            fetch='fetchone'
        )[0]

    async def readall(self, columns_select: ColumnsList | None, **columns_where) -> list[ResultDatabaseRequest]:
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
            columns_where=columns_where,
            fetch='fetchall'
        )

    async def update(
        self,
        columns_where: ColumnsWithParams,
        columns_returning: ColumnsList | None,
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
        :param ColumnsList | None columns_returning: :code:`RETURNING {columns_returning}`
        :param dict[str] **columns_set: :code:`SET {columns_set}`
        :return ResultDatabaseRequest: Если *columns_returning* равен :code:`None`.
        """
        result = await self._update(
            columns_set=columns_set,
            columns_where=columns_where,
            columns_returning=columns_returning
        )

        if columns_returning is None:
            return result[0]
        return result