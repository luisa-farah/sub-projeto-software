from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Avaliacao
from app.schemas import AvaliacaoCreate


def create_avaliacao(db: Session, avaliacao_in: AvaliacaoCreate) -> Avaliacao:
    avaliacao = Avaliacao(
        email_avaliador=avaliacao_in.email_avaliador,
        email_avaliado=avaliacao_in.email_avaliado,
        comentarios=avaliacao_in.comentarios,
        nota=avaliacao_in.nota,
        data_avaliacao=avaliacao_in.data_avaliacao or datetime.now(timezone.utc),
    )
    db.add(avaliacao)
    db.commit()
    db.refresh(avaliacao)
    return avaliacao


def list_avaliacoes(db: Session) -> list[Avaliacao]:
    statement = select(Avaliacao).order_by(Avaliacao.id.desc())
    return list(db.scalars(statement).all())


def get_avaliacao(db: Session, avaliacao_id: int) -> Avaliacao | None:
    return db.get(Avaliacao, avaliacao_id)


def delete_avaliacao(db: Session, avaliacao: Avaliacao) -> None:
    db.delete(avaliacao)
    db.commit()
