from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Avaliacao(Base):
    __tablename__ = "avaliacoes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email_avaliador: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    email_avaliado: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    comentarios: Mapped[str] = mapped_column(Text, nullable=False)
    nota: Mapped[int] = mapped_column(Integer, nullable=False)
    data_avaliacao: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
