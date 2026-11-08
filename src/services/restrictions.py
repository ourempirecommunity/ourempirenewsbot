from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime
    from libapitelethon.types import UserId
    from typedefs import DictRestriction, StringError
    from constants.enums import RestrictionType

from libapitelethon.integrations.aiogram import ApiTelethonAiogram

from database.repositories import RepositoryRestrictions
from models import Restriction
from utils import fromtimestamp


class ServiceRestrictions:
    def __init__(
        self,
        repository: RepositoryRestrictions,
        api_telethon: ApiTelethonAiogram
    ) -> None:
        self.repo=repository
        self._th=api_telethon

    async def _to_model(self, restriction_dict: DictRestriction) -> Restriction:
        user = await self._th.get_user_aiogram(restriction_dict['user_id'])
        admin = await self._th.get_user_aiogram(restriction_dict['admin_id'])

        until_date = fromtimestamp(restriction_dict['until_date'])
        register_date = fromtimestamp(restriction_dict['register_date'])

        return Restriction(
            id=restriction_dict['id'],
            user=user,
            admin=admin,
            type=restriction_dict['type'],
            reason=restriction_dict['reason'],
            reason_forgive=restriction_dict['reason_forgive'],
            is_active=restriction_dict['is_active'],
            until_date=until_date,
            register_date=register_date
        )


    async def create(
        self,
        user_id: UserId,
        admin_id: UserId,
        restriction_type: RestrictionType,
        reason: str,
        until_date: datetime | None
    ) -> None | StringError:
        result = await self.repo.create(
            user_id=user_id,
            admin_id=admin_id,
            restriction_type=restriction_type,
            reason=reason,
            until_date=until_date.timestamp()
        )

        if not result.success:
            return result.error_text

    async def get(self, restriction_id: str) -> Restriction | StringError:
        result = await self.repo.read(
            columns_select=None,
            id=restriction_id
        )

        if not result.success:
            return result.error_text

        return await self._to_model(result.obj)

    async def get_from_user(
        self,
        user_id: UserId,
        restriction_type: RestrictionType,
        only_active: bool
    ) -> list[Restriction | StringError] | None:
        results = await self.repo.readall(
            columns_select=None,
            user_id=user_id,
            type=restriction_type.value,
            is_active=only_active
        )

        restrictions: list[Restriction] = []
        for result in results:
            if not result.success:
                return [f'Ошибка во время извлечения наказаний: \'{result.error_text}\'']
            restrictions.append(await self._to_model(result.obj))

        return restrictions if restrictions else None

    async def get_register_date(self, restriction_id: str) -> datetime | StringError:
        result = await self.repo.get_register_date(restriction_id)

        if not result.success:
            return result.error_text

        return fromtimestamp(result.obj['register_date'])


    async def update_reason(self, restriction_id: str, new_reason: str) -> None | StringError:
        result = await self.repo.update_reason(restriction_id, new_reason)

        if not result.success:
            return result.error_text

    async def update_reason_forgive(self, restriction_id: str, new_reason_forgive: str) -> None | StringError:
        result = await self.repo.update_reason_forgive(restriction_id, new_reason_forgive)

        if not result.success:
            return result.error_text

    async def update_is_active(self, restriction_id: str, new_is_active: bool) -> None | StringError:
        result = await self.repo.update_is_active(restriction_id, new_is_active)

        if not result.success:
            return result.error_text

    async def update_until_date(self, restriction_id: str, new_until_date: datetime) -> None | StringError:
        result = await self.repo.update_until_date(restriction_id, new_until_date.timestamp())

        if not result.success:
            return result.error_text

    async def delete(self, restriction_id: str) -> None | StringError:
        result = await self.repo.delete_restriction(restriction_id)

        if not result.success:
            return result.error_text


    async def delete_expired(self) -> int | StringError:
        result = await self.repo.delete_expired()

        if not result.success:
            return result.error_text

        return result.rowcount

    async def sync_activity(self) -> int | StringError:
        result = await self.repo.sync_activity()

        if not result.success:
            return result.error_text

        return result.rowcount


    async def deactivate(self, restriction_id: str, reason_forgive: str) -> None | StringError:
        result = await self.repo.update(
            columns_where={'id': restriction_id},
            reason_forgive=reason_forgive,
            is_active=False
        )

        if not result.success:
            return result.error_text