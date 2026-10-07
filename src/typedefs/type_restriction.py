from __future__ import annotations
from enum import Enum


class TypeRestriction(str, Enum):
    appeal: str = 'appeal'
    ban: str = 'ban'
    mute: str = 'mute'
    kick: str = 'kick'
    crm: str = 'crm'