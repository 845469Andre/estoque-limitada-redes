from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.estoque_service import EstoqueService
from app.api.dependencies import get_usuario_atual
from app.api.schemas import MaterialCreate, MaterialResponse

router = APIRouter(prefix="/materiais", tags=["Materiais"], dependencies=[Depends(get_usuario_atual)])


@router.get("", response_model=list[MaterialResponse])
def listar_materiais(db: Session = Depends(get_db)):
    return EstoqueService.listar_materiais(db)


@router.post("", response_model=MaterialResponse, status_code=status.HTTP_201_CREATED)
def criar_material(dados: MaterialCreate, db: Session = Depends(get_db)):
    return EstoqueService.salvar_material(db, dados.model_dump())


@router.put("/{material_id}", response_model=MaterialResponse)
def editar_material(material_id: int, dados: MaterialCreate, db: Session = Depends(get_db)):
    return EstoqueService.salvar_material(db, dados.model_dump(), material_id)
