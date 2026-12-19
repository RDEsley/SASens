# SASENS IA

Sistema de analise de sentimentos para textos e postagens, com classificacao automatica em `positivo`, `negativo` e `neutro`, explicacao descritiva e dashboard de tendencia temporal.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.1A?logo=fastapi&logoColor=white&color=009688)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-20232A?logo=react&logoColor=61DAFB)](https://react.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## Visão Geral

O SASENS foi estruturado como um MVP completo, com foco em:

- experiencia simples para analise de texto;
- arquitetura separada entre frontend e backend;
- pipeline de NLP local (sem custo por requisição);
- historico de analises e painel de tendencias.

### Funcionalidades

- Analise de sentimento em tempo real (`/analyze`)
- Resultado com:
  - classe de sentimento;
  - score de confianca;
  - explicacao curta em linguagem natural
- Historico com filtro por sentimento (`/history`)
- Dashboard de tendencia temporal por sentimento (`/trends`)
- Feedback de classificacao com voto de acerto/erro (`/feedback`)
- Metricas basicas de qualidade percebida com recorte por classe (`/metrics`)
- Fallback heuristico quando o modelo NLP não estiver disponivel

---

## Arquitetura

```mermaid
flowchart LR
userInput[Texto do usuario] --> frontend[React App]
frontend -->|POST /analyze| api[FastAPI]
api --> sentiment[SentimentService]
sentiment --> hfModel[HF Model Local]
api --> historyRepo[HistoryRepository]
historyRepo --> sqlite[(SQLite)]
frontend -->|GET /history| api
frontend -->|GET /trends| api
```

### Estrutura de Pastas

```text
SASens/
|- backend/                # API, NLP e persistencia
|- frontend/               # Frontend React
|- docs/                   # Documentacao de estrutura
|- README.md
```

Documentacao complementar:

- `docs/PROJECT_STRUCTURE.md`
- `backend/README.md`
- `frontend/README.md`

---

## Stack Tecnológica

- **Frontend**: React, React Router, Testing Library
- **Backend**: FastAPI, Pydantic, Uvicorn
- **ML/NLP**: Hugging Face Transformers
- **Banco**: SQLite
- **Testes**: `pytest` e `react-scripts test`

---

## Como Executar

### Onboarding Rápido (backend + frontend)

Execute os comandos abaixo a partir da raiz do projeto.

Terminal 1 (Backend):

```bash
cd backend
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Terminal 2 (Frontend):

```bash
cd frontend
npm install
npm start
```

Aplicacao:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`

### Configuração de ambiente (frontend)

Por padrao, o frontend usa `http://localhost:8000`. Para customizar:

```bash
# frontend/.env
REACT_APP_API_URL=http://localhost:8000
```

---

## API Endpoints

| Metodo | Endpoint | Descrição |
|---|---|---|
| `GET` | `/health` | Healthcheck da API |
| `POST` | `/analyze` | Analisa sentimento de um texto |
| `GET` | `/history?limit=20&label=positivo` | Lista historico (com filtro opcional) |
| `GET` | `/trends?days=7` | Serie temporal por sentimento |
| `POST` | `/feedback` | Registra feedback de acerto/erro por analise |
| `GET` | `/metrics` | Retorna metricas agregadas e por classe de sentimento |
| `POST` | `/training/export` | Exporta dataset rotulado para re-treino offline |
| `GET` | `/models/versions` | Lista versoes treinadas e versao ativa |
| `POST` | `/models/activate` | Ativa uma versao treinada para inferencia |

### Exemplo de requisição

```json
{
  "text": "Gostei muito do atendimento!"
}
```

### Exemplo de resposta

```json
{
  "id": 12,
  "text": "Gostei muito do atendimento!",
  "label": "positivo",
  "score": 0.91,
  "explanation": "tom predominantemente positivo, com alta confianca (texto curto).",
  "created_at": "2026-03-24T18:00:00+00:00"
}
```

---

## Testes

Backend:

```bash
cd backend
python -m pytest
```

Frontend:

```bash
cd frontend
npx react-scripts test --watchAll=false
```

---

## Modelo de ML

Modelo principal utilizado:

- `cardiffnlp/twitter-xlm-roberta-base-sentiment`

Caso o modelo/dependencias não estejam disponiveis, o sistema usa fallback heuristico.

Forcar fallback:

```bash
# Windows
set SASENS_FORCE_FALLBACK=1

# Linux/macOS
export SASENS_FORCE_FALLBACK=1
```

### Pipeline de Aprendizado Offline

1) Colete feedback no app (`/feedback`) com likes/dislikes e, opcionalmente, `corrected_label`.

2) Exporte dataset treinavel:

```bash
curl -X POST http://localhost:8000/training/export
```

3) Instale dependencias de treino (uma vez):

```bash
cd backend
pip install -r requirements-ml.txt
```

4) Rode re-treino offline:

```bash
cd backend
python scripts/retrain.py --dataset-path "data/training/<arquivo_exportado>.jsonl"
```

5) Ative uma versao treinada:

```bash
curl -X POST http://localhost:8000/models/activate \
  -H "Content-Type: application/json" \
  -d "{\"version\":\"vYYYYMMDD_HHMMSS\"}"
```

---

## Limitações Atuais

- Warm-up inicial pode aumentar latencia na primeira inferencia.
- Sarcasmo/ironia e linguagem muito contextual podem reduzir acuracia.
- SQLite e ideal para MVP local; para producao, recomenda-se banco gerenciado.

---

## Roadmap

- [ ] Autenticacao (JWT/OAuth)
- [ ] Dashboard com KPIs comparativos por periodo
- [ ] Integracao com fontes externas (redes sociais)
- [ ] Fine-tuning com dataset de dominio

---

## Licença

Este projeto esta sob a licenca [MIT](LICENSE).

---

<div align="center">

<a href="https://github.com/RDEsley"><img src="https://github.com/RDEsley.png?size=200" width="100" alt="Richard Oliveira"></a>

**Richard Oliveira**<br>
Full Stack Developer · Fundador da [Fate Eight Tech](https://fateeight.com.br)

[GitHub](https://github.com/RDEsley) · [LinkedIn](https://linkedin.com/in/richardesley) · [Portfólio](https://richardesley.dev)

<sub>Feito em Brasília, DF</sub>

</div>
