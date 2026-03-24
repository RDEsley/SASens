import React from "react";

const LABEL_STYLE = {
  positivo: "sentiment-positive",
  negativo: "sentiment-negative",
  neutro: "sentiment-neutral",
};

function ResultCard({ result, onFeedback, feedbackLoading, activeVote }) {
  if (!result) {
    return (
      <section className="result-card empty-state">
        <h2>Resultado da analise</h2>
        <p>Envie um texto para receber classificacao de sentimento e explicacao.</p>
      </section>
    );
  }

  const percentage = Math.round(result.score * 100);
  const sentimentClass = LABEL_STYLE[result.label] || "sentiment-neutral";

  return (
    <section className="result-card">
      <div className="result-card-top">
        <h2>Resultado da analise</h2>
        <div className={`sentiment-tag ${sentimentClass}`}>{result.label}</div>
      </div>
      <div className="confidence-meter">
        <div className="confidence-fill" style={{ width: `${percentage}%` }} />
      </div>
      <p className="score-text">Confianca do modelo: {percentage}%</p>
      <p className="explanation-text">{result.explanation}</p>
      <p className="source-text">
        <strong>Texto analisado:</strong> {result.text}
      </p>
      <div className="feedback-row">
        <p>Esse resultado fez sentido?</p>
        <div className="feedback-actions">
          <button
            type="button"
            className={`feedback-button ${activeVote === "like" ? "selected-like" : ""}`}
            onClick={() => onFeedback("like")}
            disabled={feedbackLoading}
            aria-label="Feedback positivo"
          >
            👍 Acertou
          </button>
          <button
            type="button"
            className={`feedback-button ${activeVote === "dislike" ? "selected-dislike" : ""}`}
            onClick={() => onFeedback("dislike")}
            disabled={feedbackLoading}
            aria-label="Feedback negativo"
          >
            👎 Errou
          </button>
        </div>
      </div>
    </section>
  );
}

export default ResultCard;
