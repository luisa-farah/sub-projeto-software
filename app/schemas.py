from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AvaliacaoBase(BaseModel):
    email_avaliador: EmailStr
    email_avaliado: EmailStr
    comentarios: str = Field(min_length=1, max_length=5000)
    nota: int = Field(ge=0, le=10)
    data_avaliacao: datetime | None = None


class AvaliacaoCreate(AvaliacaoBase):
    pass


class AvaliacaoRead(AvaliacaoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    data_avaliacao: datetime
