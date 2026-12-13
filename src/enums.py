from __future__ import annotations
from enum import StrEnum


class RestrictionType(StrEnum):
    APPEAL = 'APPEAL'
    BAN = 'BAN'
    MUTE = 'MUTE'
    KICK = 'KICK'
    CRM = 'CRM'
    ALL = 'ALL'

class AppealStatus(StrEnum):
    SENDED = 'SENDED'
    TAKEN = 'TAKEN'
    DENIED = 'DENIED'
    TIMEOUTED = 'TIMEOUTED'
    FORGIVED = 'FORGIVED'
    REJECTED = 'REJECTED'

class AppealMessageSender(StrEnum):
    USER = 'USER'
    ADMIN = 'ADMIN'
    BOT = 'BOT'