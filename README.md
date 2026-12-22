# Controle de Estoque — Limitada Redes

Aplicativo simples para controlar os materiais de uma empresa de instalação de redes de proteção.
Projeto da Atividade Extensionista II (Uninter), feito em **Python + FastAPI + SQLAlchemy**, com tela em HTML, CSS e JavaScript.

## O que faz
- Cadastra e corrige materiais
- Registra entradas e saídas
- Mostra o saldo e avisa quando o material está acabando
- Guarda o histórico: o que mudou, quando e quem registrou

## Como rodar (Windows)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```
Abra `http://127.0.0.1:8000`. A documentação da API fica em `http://127.0.0.1:8000/docs`.

Usuários criados no primeiro uso: `ismael` e `andre`, senha `redes123`.
São dados de demonstração: o aplicativo foi feito para rodar no computador ou na rede local, não na internet.

## Organização do código
| Pasta | Função |
|---|---|
| `app/static` | A tela que o usuário vê |
| `app/api` | Recebe os pedidos da tela e confere os dados |
| `app/application` | Regras do estoque (ex.: não retirar mais do que tem) |
| `app/domain` | Tipos de movimentação e mensagens de erro |
| `app/infrastructure` | Banco de dados e senhas |

## Testes
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```
