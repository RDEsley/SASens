import React from "react";

const SENTIMENT_CLASS = {
  positivo: "sentiment-positive",
  negativo: "sentiment-negative",
  neutro: "sentiment-neutral",
};

function HistoryList({ items, filter, onFilterChange, loading }) {
  return (
    <section className="history-section">
      <div className="history-header">
        <h2>Historico de analises</h2>
        <select
          value={filter}
          onChange={(e) => onFilterChange(e.target.value)}
          disabled={loading}
        >
          <option value="todos">Todos</option>
          <option value="positivo">Positivo</option>
          <option value="negativo">Negativo</option>
          <option value="neutro">Neutro</option>
        </select>
      </div>

      {loading ? <p>Carregando historico...</p> : null}

      {!loading && items.length === 0 ? (
        <p>Nenhuma analise encontrada para o filtro selecionado.</p>
      ) : null}

      <ul className="history-list">
        {items.map((item) => (
          <li key={item.id} className="history-item">
            <div className="history-top">
              <strong className={`history-label ${SENTIMENT_CLASS[item.label] || "sentiment-neutral"}`}>
                {item.label}
              </strong>
              <span>{Math.round(item.score * 100)}%</span>
            </div>
            <p className="history-text">{item.text}</p>
            <small>{new Date(item.created_at).toLocaleString("pt-BR")}</small>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default HistoryList;
