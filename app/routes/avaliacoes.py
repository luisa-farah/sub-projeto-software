from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from auth import require_admin, verify_token
from app.crud import create_avaliacao, delete_avaliacao, get_avaliacao, list_avaliacoes
from app.database import get_db
from app.schemas import AvaliacaoCreate, AvaliacaoRead

router = APIRouter(prefix="/avaliacoes", tags=["avaliacoes"])


@router.post(
    "",
    response_model=AvaliacaoRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin())],
)
def cadastrar_avaliacao(avaliacao_in: AvaliacaoCreate, db: Session = Depends(get_db)):
    return create_avaliacao(db, avaliacao_in)


@router.get(
    "",
    response_model=list[AvaliacaoRead],
    dependencies=[Depends(verify_token)],
)
def listar_avaliacoes(db: Session = Depends(get_db)):
    return list_avaliacoes(db)


@router.delete(
    "/{avaliacao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(require_admin())],
)
def remover_avaliacao(avaliacao_id: int, db: Session = Depends(get_db)):
    avaliacao = get_avaliacao(db, avaliacao_id)
    if avaliacao is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Avaliacao not found")
    delete_avaliacao(db, avaliacao)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
