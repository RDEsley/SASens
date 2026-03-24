import React, { useState } from "react";

function SearchBar({ onAnalyze, loading }) {
  const [query, setQuery] = useState("");
  const [error, setError] = useState("");

  const handleSearch = async (e) => {
    e.preventDefault();
    const normalized = query.trim();

    if (!normalized) {
      setError("Digite um texto para analisar.");
      return;
    }

    if (normalized.length > 1000) {
      setError("O texto deve ter no máximo 1000 caracteres.");
      return;
    }

    setError("");
    await onAnalyze(normalized);
  };

  return (
    <form className="search-bar" onSubmit={handleSearch}>
      <div className="section-heading">
        <h2>Analisar novo texto</h2>
        <p>Cole mensagem, comentario ou legenda para classificar o sentimento.</p>
      </div>
      <label htmlFor="analysis-input" className="sr-only">
        Texto para analise
      </label>
      <textarea
        id="analysis-input"
        placeholder="Cole uma mensagem, comentario ou postagem..."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        rows={4}
        maxLength={1000}
      />
      <div className="search-bar-actions">
        <small>Limite: {query.length}/1000 caracteres</small>
        <button type="submit" disabled={loading}>
          {loading ? "Analisando..." : "Analisar sentimento"}
        </button>
      </div>
      {error && <p className="error-message">{error}</p>}
    </form>
  );
}

export default SearchBar;
