from aiohttp import ClientSession

from ..dtos import WikiUser
from ..typedefs import GetUserResponse
from ..exceptions.dokuwiki import *


class DokuWikiAPI:
    """
    Класс для взаимодействия с API DokuWiki через JSON.

    TODO Всё ооочнь сыро, включая обработки ошибок. Нужно дополировывать.
    """

    def __init__(self, url: str, token: str) -> None:
        self._url: str = url + '/lib/exe/jsonrpc.php'
        self._token: str = token
        self._id: int = 0
        self._headers: dict[str, str] = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Bearer {token}'
        }

    def _get_payload(self, method: str, params: list | None = None) -> dict[str, str]:
        self._id += 1
        return {
            'jsonrpc': '2.0',
            'method': method,
            'params': params or [],
            'id': self._id
        }

    async def connect(self) -> str:
        async with ClientSession() as session:
            async with session.post(
                self._url,
                headers=self._headers,
                json=self._get_payload('core.getWikiTitle')
            ) as response:
                if response.status != 200:
                    raise DokuWikiHTTPError(response)

                data = await response.json()
                if 'error' in data:
                    raise DokuWikiAPIError(data)

                return data['result']


    async def register_user(
        self,
        login: str,
        password: str,
        name: str | None = None,
        mail: str | None = None
    ) -> bool:
        async with ClientSession() as session:
            async with session.post(
                self._url,
                headers=self._headers,
                json=self._get_payload('plugin.vkuskiyutils.registerUser', [login, password, name or '', mail or ''])
            ) as response:
                if response.status != 200:
                    raise DokuWikiHTTPError(response)

                data: dict[str] = await response.json()
                if 'error' in data:
                    error: dict[str] = data['error']
                    if error.get('code') == 120:
                        raise DokuWikiUserExists(error.get('message'))
                    raise DokuWikiAPIError(data)

                return data['result']

    async def get_user(self, login: str) -> WikiUser:
        async with ClientSession() as session:
            async with session.post(
                self._url,
                headers=self._headers,
                json=self._get_payload('plugin.vkuskiyutils.getUser', [login])
            ) as response:
                if response.status != 200:
                    raise DokuWikiHTTPError(response)

                data: dict[str] = await response.json()
                if 'error' in data:
                    raise DokuWikiAPIError(data)

                res: GetUserResponse = data['result']
                if res is False:
                    raise DokuWikiUserNotFound(login)
                return WikiUser(**res)

    async def get_namespaces(self, category: str | None = None) -> list[str]:
        category = category or ''

        async with ClientSession() as session:
            async with session.post(
                self._url,
                headers=self._headers,
                json=self._get_payload('plugin.vkuskiyutils.getNamespaces', [category])
            ) as response:
                if response.status != 200:
                    raise DokuWikiHTTPError(response)

                data: dict[str] = await response.json()
                if 'error' in data:
                    raise DokuWikiAPIError(data)

                return data['result']

    async def change_user_email(self, login: str, new_email: str) -> bool:
        async with ClientSession() as session:
            async with session.post(
                self._url,
                headers=self._headers,
                json=self._get_payload('plugin.vkuskiyutils.changeUserEmail', [login, new_email])
            ) as response:
                if response.status != 200:
                    raise DokuWikiHTTPError(response)

                data: dict[str] = await response.json()
                if 'error' in data:
                    raise DokuWikiAPIError(data)

                return data['result']

    async def add_user_role(self, login: str, new_role: str) -> bool:
        async with ClientSession() as session:
            async with session.post(
                self._url,
                headers=self._headers,
                json=self._get_payload('plugin.vkuskiyutils.addUserRole', [login, new_role])
            ) as response:
                if response.status != 200:
                    raise DokuWikiHTTPError(response)

                data: dict[str] = await response.json()
                if 'error' in data:
                    raise DokuWikiAPIError(data)

                return data['result']
