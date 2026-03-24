import React from "react";

function Header() {
  return (
    <header className="app-header">
      <div className="app-header-top">
        <div>
          <p className="eyebrow">SASENS IA</p>
          <h1>Painel de Inteligencia de Sentimentos</h1>
          <p className="header-subtitle">
            Analise mensagens e postagens com classificacao automatica, historico e tendencia.
          </p>
        </div>
        <div className="header-status-card">
          <span>Ambiente</span>
          <strong>Local MVP</strong>
          <small>Backend: FastAPI • Frontend: React</small>
        </div>
      </div>
    </header>
  );
}

export default Header;
