from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.models import UsuarioModel
from app.application.estoque_service import EstoqueService
from app.api.dependencies import get_usuario_atual
from app.api.schemas import MovimentacaoCreate, MovimentacaoResponse

router = APIRouter(prefix="/movimentacoes", tags=["Entradas e saídas"])


@router.post("", response_model=MovimentacaoResponse, status_code=status.HTTP_201_CREATED)
def movimentar_estoque(
    dados: MovimentacaoCreate,
    db: Session = Depends(get_db),
    usuario: UsuarioModel = Depends(get_usuario_atual),
):
    return EstoqueService.registrar_movimentacao(db, usuario, **dados.model_dump())


@router.get("", response_model=list[MovimentacaoResponse])
def listar_historico(
    db: Session = Depends(get_db),
    _: UsuarioModel = Depends(get_usuario_atual),
):
    return EstoqueService.listar_movimentacoes(db)
