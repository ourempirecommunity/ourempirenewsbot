from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from aiogram.types import InlineKeyboardMarkup

from ..bot.keyboards import wiki_options as keyboard_wiki_options
from ..config import DOKUWIKI_GROUPS


@dataclass(frozen=True)
class WikiUser:
    """
    Класс учётной записи из Вики (используя плагин Vkuskiy Utils).
    """

    login: str
    """Логин"""
    grps: list[str]
    """Группы, то бишь права доступа"""
    name: str | None = None
    """*Optional*. Полное имя"""
    mail: str | None = None
    """*Optional*. Электронная почта"""

    @property
    def name_api(self) -> str:
        """Если полное имя отсутствует, возвращается пустая строка, а не :code:`None`. Такой подход требуется от DokuWiki (вроде)."""
        return self.name if self.name else ''

    @property
    def mail_api(self) -> str:
        """Если элпочта отсутствует, возвращается пустая строка, а не :code:`None`. Такой подход требуется от DokuWiki (вроде)."""
        return self.mail if self.mail else ''

    @property
    def mention_html(self) -> str:
        name = self.name or self.login
        return f'<a href="https://wiki.ourempire.pro/doku.php?do=profile">{name}</a>'

    @property
    def text(self) -> str:
        """Оформленный текст, с инфой о пользователе"""
        groups: list[str] = [DOKUWIKI_GROUPS[grp] for grp in self.grps]
        return (
            f'👤 <b>Аккаунт {self.mention_html}</b>\n'
            f'✉️ {self.mail or "Почта не привязана"}\n\n'
            f'📑 <u>Права:</u> {", ".join(groups)}.'
        )

    @property
    def reply_markup(self) -> InlineKeyboardMarkup:
        """Инлайн клавиатура, подходящая под текущие параметры пользователя"""
        return keyboard_wiki_options(self)

