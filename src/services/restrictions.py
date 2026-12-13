from __future__ import annotations

from .base import ServiceBase
from repositories import RepositoryRestrictions


class ServiceRestrictions(ServiceBase[RepositoryRestrictions]):
    def __init__(
        self,
        repo: RepositoryRestrictions,
    ) -> None:
        self.repo = repo