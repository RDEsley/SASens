# Backend SASENS

API FastAPI responsavel por:

- classificar sentimento de textos (`/analyze`);
- listar historico (`/history`);
- gerar tendencia temporal por sentimento (`/trends`).

## Estrutura

- `app/main.py`: rotas e configuracao da API.
- `app/services/`: regra de negocio de NLP/sentimento.
- `app/repositories/`: consultas e persistencia.
- `app/schemas.py`: contratos de entrada/saida.
- `tests/`: testes automatizados.

## Execucao rapida

```bash
python -m venv .venv
# Windows
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
