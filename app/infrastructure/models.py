from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    nome = Column(String(120), nullable=False)
    login = Column(String(50), unique=True, index=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)


class MaterialModel(Base):
    __tablename__ = "materiais"
    __table_args__ = (
        CheckConstraint("quantidade_atual >= 0", name="ck_saldo_nao_negativo"),
    )

    id = Column(Integer, primary_key=True)
    nome = Column(String(120), nullable=False)
    unidade_medida = Column(String(20), nullable=False)
    estoque_minimo = Column(Float, nullable=False, default=0)
    quantidade_atual = Column(Float, nullable=False, default=0)


class MovimentacaoModel(Base):
    __tablename__ = "movimentacoes"

    id = Column(Integer, primary_key=True)
    material_id = Column(Integer, ForeignKey("materiais.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    tipo = Column(String(20), nullable=False)
    quantidade = Column(Float, nullable=False)
    observacao = Column(String(255), nullable=True)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    material = relationship("MaterialModel")
    usuario = relationship("UsuarioModel")
