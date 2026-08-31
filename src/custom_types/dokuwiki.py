from typing import Literal, TypedDict

from aiohttp import ClientSession

from .wiki_user import WikiUser
from exceptions.dokuwiki import *

from config import DOKUWIKI_URL, _DOKUWIKI_TOKEN


class _WikiUserData(TypedDict):
    login: str
    name: str | None
    mail: str | None
    grps: list[str]

class DokuWikiAPI:
    """
    Класс для взаимодействия с API DokuWiki через JSON.

    TODO Всё ооочнь сыро, включая обработки ошибок. Нужно дополировывать.
    """

    def __init__(self, url: str, token: str) -> None:
        self._url: str = url + '/lib/exe/jsonrpc.php'
        self.__token: str = token
        self._id: int = 1
        self._headers: dict[str, str] = {
            'Content-Type': 'application/json',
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

                res: _WikiUserData | Literal[False] = data['result']
                if res is False:
                    raise DokuWikiUserNotFound(login)
                return WikiUser(**res)


dw = DokuWikiAPI(DOKUWIKI_URL, _DOKUWIKI_TOKEN)
