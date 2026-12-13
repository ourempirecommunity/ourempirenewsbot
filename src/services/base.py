from __future__ import annotations
from typing import TypeVar, Generic, Any
#from dataclasses import dataclass

from repositories import RepositoryBase


T = TypeVar('T', bound='RepositoryBase[Any]')


#@dataclass
class ServiceBase(Generic[T]):
    repo: T