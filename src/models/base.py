from __future__ import annotations
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DatabaseObjectBase(BaseModel):
    model_config = ConfigDict(frozen=True)

    register_date: datetime
    """Дата создания записи"""