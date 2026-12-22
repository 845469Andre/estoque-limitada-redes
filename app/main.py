from datetime import datetime, timezone
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError

from app.infrastructure.database import Base, engine, SessionLocal
from app.infrastructure.models import UsuarioModel
from app.infrastructure.security import gerar_hash_senha
from app.domain.exceptions import DominioError
from app.api.routers import auth_router, cadastros_router, estoque_router


SENHA_INICIAL = "redes123"


def seed_dados_iniciais():
    """Cria os usuários no primeiro uso. Os materiais são cadastrados pela tela."""
    db = SessionLocal()
    try:
        if db.query(UsuarioModel).count() == 0:
            for nome, login in [("Ismael", "ismael"), ("André", "andre")]:
                db.add(UsuarioModel(nome=nome, login=login, senha_hash=gerar_hash_senha(SENHA_INICIAL)))
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_dados_iniciais()
    yield


app = FastAPI(
    title="Limitada Redes — Controle de Estoque",
    description="Cadastro de materiais, entradas, saídas, saldo e histórico.",
    version="1.0.0",
    lifespan=lifespan,
)


def montar_resposta_erro(codigo: str, mensagem: str, status_code: int, caminho: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "erro": {
                "codigo": codigo,
                "mensagem": mensagem,
                "status": status_code,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "caminho": caminho,
            }
        },
    )


@app.exception_handler(DominioError)
async def dominio_exception_handler(request: Request, exc: DominioError):
    return montar_resposta_erro(exc.codigo, exc.mensagem, exc.status_code, request.url.path)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return montar_resposta_erro("ERRO_HTTP", str(exc.detail), exc.status_code, request.url.path)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return montar_resposta_erro(
        "DADOS_INVALIDOS",
        "Confira os dados preenchidos e tente de novo.",
        422,
        request.url.path,
    )


app.include_router(auth_router.router)
app.include_router(cadastros_router.router)
app.include_router(estoque_router.router)


@app.get("/", include_in_schema=False)
def abrir_tela():
    return FileResponse(Path(__file__).parent / "static" / "index.html")
