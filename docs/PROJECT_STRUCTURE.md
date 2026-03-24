# Estrutura do Projeto

Este documento descreve a organizacao oficial do SASENS.

## Raiz

- `backend/`: API FastAPI, regras de negocio e persistencia.
- `frontend/`: aplicacao React (UI/UX e consumo da API).
- `docs/`: documentacao complementar de arquitetura e organizacao.
- `README.md`: guia principal de setup e uso.
- `.gitignore`: regras de limpeza e versionamento.

## Backend

- `backend/app/main.py`: rotas HTTP (`/health`, `/analyze`, `/history`, `/trends`).
- `backend/app/schemas.py`: contratos de entrada e saida (Pydantic).
- `backend/app/services/`: servicos de dominio (analise de sentimento).
- `backend/app/repositories/`: acesso a dados (historico e tendencias).
- `backend/app/database.py`: inicializacao e conexao SQLite.
- `backend/tests/`: testes da API.

## Frontend

- `frontend/src/pages/`: paginas de rota (`Login`, `Home`).
- `frontend/src/components/`: componentes visuais reutilizaveis.
- `frontend/src/services/`: camada de integracao HTTP com backend.
- `frontend/src/assets/`: estilos e scripts auxiliares locais.
- `frontend/src/styles.css`: tema/layout global.
- `frontend/public/`: arquivos publicos do app.

## Convencoes

- Logica de negocio no backend; frontend apenas apresenta e orquestra fluxo.
- Componentes pequenos e especializados (resultado, historico, tendencia).
- Testes proximos da camada que validam (API e UI).
- Artefatos gerados (`build`, cache, ambientes locais) nao devem ser versionados.
