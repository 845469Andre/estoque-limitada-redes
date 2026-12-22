import os
import tempfile

# Os testes usam um banco temporário, para não mexer nos dados de verdade
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/teste.db"

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="module")
def api():
    with TestClient(app) as c:
        resp = c.post("/auth/login", json={"login": "ismael", "senha": "redes123"})
        assert resp.status_code == 200
        c.headers["Authorization"] = f"Bearer {resp.json()['access_token']}"
        yield c


def criar(api, nome):
    resp = api.post("/materiais", json={"nome": nome, "unidade_medida": "m", "estoque_minimo": 5})
    assert resp.status_code == 201
    return resp.json()["id"]


def mover(api, material_id, tipo, quantidade):
    return api.post("/movimentacoes", json={"material_id": material_id, "tipo": tipo, "quantidade": quantidade})


def saldo(api, material_id):
    return next(m["quantidade_atual"] for m in api.get("/materiais").json() if m["id"] == material_id)


def test_entrada_e_saida_alteram_o_saldo(api):
    corda = criar(api, "Corda")
    assert mover(api, corda, "ENTRADA", 10.5).status_code == 201
    assert mover(api, corda, "SAIDA", 3.2).status_code == 201
    assert saldo(api, corda) == 7.3
    assert api.get("/movimentacoes").json()[0]["usuario"] == "Ismael"


def test_nao_retira_mais_do_que_tem(api):
    gancho = criar(api, "Gancho")
    mover(api, gancho, "ENTRADA", 4)
    resp = mover(api, gancho, "SAIDA", 5)
    assert resp.status_code == 409
    assert resp.json()["erro"]["codigo"] == "SALDO_INSUFICIENTE"
    assert saldo(api, gancho) == 4


def test_quantidade_zero_e_nome_repetido_sao_recusados(api):
    bucha = criar(api, "Bucha")
    assert mover(api, bucha, "ENTRADA", 0).status_code == 422
    resp = api.post("/materiais", json={"nome": "BUCHA", "unidade_medida": "un"})
    assert resp.status_code == 409


def test_editar_nao_muda_o_saldo(api):
    rede = criar(api, "Rde")
    mover(api, rede, "ENTRADA", 8)
    resp = api.put(f"/materiais/{rede}", json={"nome": "Rede", "unidade_medida": "m²", "estoque_minimo": 2})
    assert resp.status_code == 200
    assert resp.json()["quantidade_atual"] == 8


def test_sem_login_nao_acessa():
    with TestClient(app) as c:
        assert c.get("/materiais").status_code == 401
        assert c.post("/auth/login", json={"login": "ismael", "senha": "errada"}).status_code == 401
