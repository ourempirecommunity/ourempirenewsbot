from __future__ import annotations
from re import (
    IGNORECASE,
    compile as re_compile
)


PATTERN_ACTIVE_APPEALS = re_compile(r'^(активные\s+)?апелляции$', flags=IGNORECASE)
PATTERN_ACTIVE_APPEAL_USER = re_compile(r'^(активная\s+)?апелляция\s+@+([a-zA-Z0-9_]+|\d+)$', flags=IGNORECASE)
PATTERN_CONTINUE_APPEAL = re_compile(r'^продолжить апелляцию #+([a-z0-9_-]+)$')