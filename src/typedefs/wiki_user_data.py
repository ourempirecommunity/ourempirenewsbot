from typing import TypedDict, TypeAlias, Literal


class WikiUserData(TypedDict):
    login: str
    name: str | None
    mail: str | None
    grps: list[str]

GetUserResponse: TypeAlias = WikiUserData | Literal[False]
