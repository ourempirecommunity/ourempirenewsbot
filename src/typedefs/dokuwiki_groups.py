from __future__ import annotations
from enum import Enum


class DokuWikiGroups(str, Enum):
    ALL: str = 'ALL'
    USER: str = 'user'
    MEDIA: str = 'media'
    UNIQUE: str = 'unique'
    ADMIN: str = 'admin'
