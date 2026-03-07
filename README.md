# 🧠 SASENS IA – Sistema de Análise de Sentimentos AI

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![React](https://img.shields.io/badge/React-20232A?style=flat&logo=react&logoColor=61DAFB)
![MongoDB](https://img.shields.io/badge/MongoDB-4EA94B?style=flat&logo=mongodb&logoColor=white)
![Machine Learning](https://img.shields.io/badge/NLP-Sentiment%20Analysis-orange)
![License](https://img.shields.io/badge/License-MIT-green)

O **SASENS IA** é uma solução robusta de Processamento de Linguagem Natural (NLP) focada em identificar e categorizar emoções em dados textuais. O sistema permite extrair insights estratégicos de comentários do Instagram, avaliações de produtos e mensagens diretas, transformando texto bruto em dados acionáveis.

---

## ✨ Funcionalidades

* **Extração de Dados:** Suporte para coleta de comentários e menções via API do Instagram.
* **Processamento NLP:** Classificação de sentimentos (Positivo, Negativo, Neutro) e detecção de emoções.
* **Dashboard Interativo:** Visualização de gráficos de tendência e nuvem de palavras em tempo real.
* **Histórico de Análises:** Armazenamento persistente de resultados para acompanhamento temporal.

## 🛠️ Stack Tecnológica

### Back-end & Inteligência Artificial
* **Python:** Core do processamento e lógica de negócio.
* **NLP:** Utilizando `pysentimiento` (baseado em BERT/Transformers) com suporte planejado para `NLTK` ou `SpaCy`.
* **API:** Flask ou FastAPI para servir os modelos de IA.

### Front-end (Visualização)
* **React.js:** Interface moderna e componentes reativos.
* **Tailwind CSS:** Design responsivo e estilização otimizada.

### Banco de Dados
* **MongoDB:** Banco NoSQL para armazenamento flexível de documentos e metadados de sentimentos.

---

## 🚀 Instalação e Configuração

### Pré-requisitos
* Python 3.8+ e Node.js 18+
* Instância do MongoDB (Local ou Atlas)

### Configuração do Backend
1. cd backend
2. python -m venv .venv
3. source .venv/bin/activate  # (.venv\Scripts\activate no Windows)
4. pip install -r requirements.txt
5. python app.py

### Configuração do Frontend
1. cd frontend
2. npm install
3. npm start

---

## 🤝 Contribuição

1. Faça um **Fork** do repositório.
2. Crie uma **Branch** (`git checkout -b feature/sua-feature`).
3. Dê um **Commit** (`git commit -m 'feat: Adiciona nova funcionalidade'`).
4. Faça o **Push** (`git push origin feature/sua-feature`).
5. Abra um **Pull Request**.

---

## 👨‍💻 Equipe

* **Richard Oliveira** - [GitHub](https://github.com/RDEsley)
* **Fernanda Mey** - [GitHub](https://github.com/FeMeNiKi)
* **Matheus**

---
Este projeto está sob a licença MIT. Desenvolvido com ❤️ pela equipe SASENS.
