from __future__ import annotations
from enum import Enum


class RestrictionType(str, Enum):
    APPEAL: str = 'APPEAL'
    BAN: str = 'BAN'
    MUTE: str = 'MUTE'
    KICK: str = 'KICK'
    CRM: str = 'CRM'
    ALL: str = 'ALL'