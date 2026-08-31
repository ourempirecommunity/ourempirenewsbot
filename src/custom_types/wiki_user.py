from dataclasses import dataclass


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


# class _WikiUser:
#     """
#     Класс учётной записи из Вики (используя плагин Vkuskiy Utils).
#     """

#     login: str
#     """Логин"""
#     name: str | None
#     """*Optional*. Полное имя"""
#     mail: str | None
#     """*Optional*. Электронная почта"""
#     grps: list[str]
#     """Группы, то бишь права доступа"""

#     def __init__(
#         self,
#         login: str,
#         name: str | None,
#         mail: str | None,
#         grps: list[str]
#     ) -> None:
#         self.login=login
#         self.name=name if name else None
#         self.mail=mail if mail else None
#         self.grps=grps

#     @property
#     def name_api(self) -> str:
#         """Если полное имя отсутствует, возвращается пустая строка, а не :code:`None`. Такой подход требуется от DokuWiki (вроде)."""
#         return self.name if self.name else ''

#     @property
#     def mail_api(self) -> str:
#         """Если элпочта отсутствует, возвращается пустая строка, а не :code:`None`. Такой подход требуется от DokuWiki (вроде)."""
#         return self.mail if self.mail else ''