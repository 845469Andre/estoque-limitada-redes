from sqlalchemy.orm import Session
from app.domain.enums import TipoMovimentacao
from app.domain.exceptions import (
    MaterialDuplicadoError,
    RecursoNaoEncontradoError,
    SaldoInsuficienteError,
)
from app.infrastructure.models import MaterialModel, MovimentacaoModel, UsuarioModel


class EstoqueService:
    """Regras de negócio do estoque."""

    @staticmethod
    def listar_materiais(db: Session) -> list[MaterialModel]:
        return sorted(db.query(MaterialModel).all(), key=lambda m: m.nome.casefold())

    @staticmethod
    def buscar_material(db: Session, material_id: int) -> MaterialModel:
        material = db.get(MaterialModel, material_id)
        if not material:
            raise RecursoNaoEncontradoError("Material não encontrado.")
        return material

    @staticmethod
    def salvar_material(db: Session, dados: dict, material_id: int | None = None) -> MaterialModel:
        # Sem material_id: cadastra um novo. Com material_id: corrige o existente.
        material = EstoqueService.buscar_material(db, material_id) if material_id else MaterialModel()

        for outro in db.query(MaterialModel).all():
            if outro.id != material_id and outro.nome.casefold() == dados["nome"].casefold():
                raise MaterialDuplicadoError(dados["nome"])

        for campo, valor in dados.items():
            setattr(material, campo, valor)
        db.add(material)
        db.commit()
        db.refresh(material)
        return material

    @staticmethod
    def registrar_movimentacao(
        db: Session,
        usuario: UsuarioModel,
        material_id: int,
        tipo: TipoMovimentacao,
        quantidade: float,
        observacao: str | None = None,
    ) -> dict:
        material = EstoqueService.buscar_material(db, material_id)
        quantidade = round(quantidade, 2)

        # Regra principal: nunca sai mais do que existe no estoque
        if tipo == TipoMovimentacao.SAIDA and material.quantidade_atual < quantidade:
            raise SaldoInsuficienteError(material.quantidade_atual, material.unidade_medida)

        variacao = quantidade if tipo == TipoMovimentacao.ENTRADA else -quantidade
        material.quantidade_atual = round(material.quantidade_atual + variacao, 2)

        # O saldo e o histórico são gravados juntos, no mesmo commit
        movimentacao = MovimentacaoModel(
            material_id=material.id,
            usuario_id=usuario.id,
            tipo=tipo.value,
            quantidade=quantidade,
            observacao=(observacao or "").strip() or None,
        )
        db.add(movimentacao)
        db.commit()
        db.refresh(movimentacao)
        return EstoqueService._para_dict(movimentacao)

    @staticmethod
    def listar_movimentacoes(db: Session, limite: int = 100) -> list[dict]:
        movimentacoes = db.query(MovimentacaoModel).order_by(MovimentacaoModel.id.desc()).limit(limite)
        return [EstoqueService._para_dict(m) for m in movimentacoes]

    @staticmethod
    def _para_dict(m: MovimentacaoModel) -> dict:
        return {
            "id": m.id,
            "material": m.material.nome,
            "unidade_medida": m.material.unidade_medida,
            "usuario": m.usuario.nome,
            "tipo": m.tipo,
            "quantidade": m.quantidade,
            "observacao": m.observacao,
            "criado_em": m.criado_em,
        }
