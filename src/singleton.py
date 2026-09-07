from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from libretranslatepy import LibreTranslateAPI
    from .database.db_query import Database
    from .dokuwiki.dokuwiki import DokuWikiAPI

from .exceptions.singleton import *


_db: Database | None = None
_dw: DokuWikiAPI | None = None
_lt: LibreTranslateAPI | None = None


def set_db(db: Database) -> None:
    global _db
    _db = db

def set_dw(dw: DokuWikiAPI) -> None:
    global _dw
    _dw = dw

def set_lt(lt: LibreTranslateAPI) -> None:
    global _lt
    _lt = lt


def get_db() -> Database:
    global _db
    if _db is None:
        raise SingletonObjectNotGived('Database')
    return _db

def get_dw() -> DokuWikiAPI:
    global _dw
    if _dw is None:
        raise SingletonObjectNotGived('DokuWiki')
    return _dw

def get_lt() -> LibreTranslateAPI:
    global _lt
    if _lt is None:
        raise SingletonObjectNotGived('LibreTranslate')
    return _lt

