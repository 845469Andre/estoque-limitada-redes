from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator
from app.domain.enums import TipoMovimentacao


# --- Login ---
class LoginRequest(BaseModel):
    login: str = Field(..., min_length=1, max_length=50)
    senha: str = Field(..., min_length=1, max_length=72)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nome: str


# --- Materiais ---
class MaterialCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    unidade_medida: str = Field(..., min_length=1, max_length=20)
    estoque_minimo: float = Field(default=0, ge=0, le=1_000_000)

    @field_validator("nome", "unidade_medida", mode="before")
    @classmethod
    def tirar_espacos(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor


class MaterialResponse(BaseModel):
    id: int
    nome: str
    unidade_medida: str
    estoque_minimo: float
    quantidade_atual: float

    model_config = {"from_attributes": True}


# --- Movimentações ---
class MovimentacaoCreate(BaseModel):
    material_id: int = Field(..., gt=0)
    tipo: TipoMovimentacao
    quantidade: float = Field(..., ge=0.01, le=1_000_000)
    observacao: str | None = Field(default=None, max_length=255)


class MovimentacaoResponse(BaseModel):
    id: int
    material: str
    unidade_medida: str
    usuario: str
    tipo: str
    quantidade: float
    observacao: str | None
    criado_em: datetime

    @field_validator("criado_em")
    @classmethod
    def marcar_utc(cls, valor: datetime) -> datetime:
        # O SQLite não guarda o fuso; avisamos que é UTC para a tela mostrar a hora local.
        return valor.replace(tzinfo=timezone.utc)
