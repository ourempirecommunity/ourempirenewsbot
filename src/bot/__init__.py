from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aiogram import Router

# Импорты роутеров используются в динамически составляемом списке routers
from .handlers import rt as router_handlers # type: ignore[reportUnusedImport]


routers: list[Router] = [v for k, v in locals().items() if k.startswith('router_')]
__all__ = ('routers',)