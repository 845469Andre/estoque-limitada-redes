class DominioError(Exception):
    """Exceção base para regras de negócio."""
    def __init__(self, codigo: str, mensagem: str, status_code: int = 400):
        self.codigo = codigo
        self.mensagem = mensagem
        self.status_code = status_code
        super().__init__(mensagem)


class RecursoNaoEncontradoError(DominioError):
    def __init__(self, mensagem: str):
        super().__init__(codigo="RECURSO_NAO_ENCONTRADO", mensagem=mensagem, status_code=404)


class MaterialDuplicadoError(DominioError):
    def __init__(self, nome: str):
        super().__init__(
            codigo="MATERIAL_DUPLICADO",
            mensagem=f"Já existe um material chamado \"{nome}\".",
            status_code=409,
        )


class SaldoInsuficienteError(DominioError):
    def __init__(self, saldo_disponivel: float, unidade_medida: str):
        saldo = f"{saldo_disponivel:g}".replace(".", ",")
        super().__init__(
            codigo="SALDO_INSUFICIENTE",
            mensagem=f"Não dá para retirar essa quantidade. Você tem {saldo} {unidade_medida} em estoque.",
            status_code=409,
        )


class CredenciaisInvalidasError(DominioError):
    def __init__(self):
        super().__init__(codigo="CREDENCIAIS_INVALIDAS", mensagem="Usuário ou senha incorretos.", status_code=401)
