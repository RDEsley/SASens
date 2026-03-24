import React, { useMemo } from "react";

function TrendDashboard({ points, days, onDaysChange, loading }) {
  const maxTotal = useMemo(() => {
    if (!points.length) {
      return 1;
    }
    return Math.max(...points.map((point) => point.total || 0), 1);
  }, [points]);

  return (
    <section className="trend-section">
      <div className="trend-header">
        <h2>Tendencia por sentimento</h2>
        <select
          value={days}
          onChange={(e) => onDaysChange(Number(e.target.value))}
          disabled={loading}
        >
          <option value={7}>Ultimos 7 dias</option>
          <option value={14}>Ultimos 14 dias</option>
          <option value={30}>Ultimos 30 dias</option>
        </select>
      </div>

      {loading ? <p>Carregando tendencia...</p> : null}

      {!loading && !points.length ? (
        <p>Ainda nao ha dados suficientes para montar a tendencia.</p>
      ) : null}

      {!loading && points.length ? (
        <div className="trend-chart" aria-label="Grafico de tendencia por sentimento">
          {points.map((point) => {
            const heightScale = ((point.total || 0) / maxTotal) * 100;
            const positiveHeight =
              point.total > 0 ? (point.positivo / point.total) * 100 : 0;
            const neutralHeight =
              point.total > 0 ? (point.neutro / point.total) * 100 : 0;
            const negativeHeight =
              point.total > 0 ? (point.negativo / point.total) * 100 : 0;

            return (
              <div key={point.date} className="trend-bar-group">
                <div
                  className="trend-bar"
                  style={{ height: `${Math.max(heightScale, 8)}%` }}
                  title={`${point.date} - total ${point.total}`}
                >
                  <div
                    className="segment segment-positive"
                    style={{ height: `${positiveHeight}%` }}
                  />
                  <div
                    className="segment segment-neutral"
                    style={{ height: `${neutralHeight}%` }}
                  />
                  <div
                    className="segment segment-negative"
                    style={{ height: `${negativeHeight}%` }}
                  />
                </div>
                <small>{point.date.slice(5)}</small>
              </div>
            );
          })}
        </div>
      ) : null}

      {!loading && points.length ? (
        <div className="trend-summary">
          <p>
            Total de registros no periodo:{" "}
            <strong>{points.reduce((sum, point) => sum + point.total, 0)}</strong>
          </p>
        </div>
      ) : null}

      <div className="trend-legend">
        <span><i className="dot dot-positive" /> Positivo</span>
        <span><i className="dot dot-neutral" /> Neutro</span>
        <span><i className="dot dot-negative" /> Negativo</span>
      </div>
    </section>
  );
}

export default TrendDashboard;
