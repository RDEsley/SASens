import React, { useCallback, useEffect, useMemo, useState } from "react";
import Header from "../components/Header";
import SearchBar from "../components/SearchBar";
import Footer from "../components/Footer";
import ResultCard from "../components/ResultCard";
import HistoryList from "../components/HistoryList";
import TrendDashboard from "../components/TrendDashboard";
import {
  analyzeText,
  fetchHistory,
  fetchMetrics,
  fetchTrends,
  submitFeedback,
} from "../services/api";

const Home = () => {
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [filter, setFilter] = useState("todos");
  const [loadingAnalyze, setLoadingAnalyze] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [loadingTrends, setLoadingTrends] = useState(false);
  const [loadingFeedback, setLoadingFeedback] = useState(false);
  const [trendDays, setTrendDays] = useState(7);
  const [trendPoints, setTrendPoints] = useState([]);
  const [metrics, setMetrics] = useState({
    total_feedbacks: 0,
    likes: 0,
    dislikes: 0,
    like_rate: 0,
    by_label: [],
  });
  const [currentVote, setCurrentVote] = useState(null);
  const [error, setError] = useState("");

  const kpis = useMemo(() => {
    const totalHistory = history.length;
    const avgConfidence = totalHistory
      ? Math.round(
          history.reduce((sum, item) => sum + item.score, 0) / totalHistory * 100
        )
      : 0;
    const positiveRate = totalHistory
      ? Math.round(
          (history.filter((item) => item.label === "positivo").length / totalHistory) * 100
        )
      : 0;
    const trendVolume = trendPoints.reduce((sum, point) => sum + point.total, 0);

    return { totalHistory, avgConfidence, positiveRate, trendVolume };
  }, [history, trendPoints]);

  const loadHistory = useCallback(async (targetFilter) => {
    setLoadingHistory(true);
    try {
      const items = await fetchHistory(targetFilter);
      setHistory(items);
    } catch (requestError) {
      setError(
        requestError.message ||
          "Nao foi possivel carregar o historico de analises."
      );
    } finally {
      setLoadingHistory(false);
    }
  }, []);

  useEffect(() => {
    loadHistory(filter);
  }, [filter, loadHistory]);

  const loadTrends = useCallback(async (days) => {
    setLoadingTrends(true);
    try {
      const points = await fetchTrends(days);
      setTrendPoints(points);
    } catch (requestError) {
      setError(
        requestError.message || "Nao foi possivel carregar a tendencia."
      );
    } finally {
      setLoadingTrends(false);
    }
  }, []);

  useEffect(() => {
    loadTrends(trendDays);
  }, [trendDays, loadTrends]);

  const loadMetrics = useCallback(async () => {
    try {
      const payload = await fetchMetrics();
      setMetrics(payload);
    } catch (requestError) {
      setError(
        requestError.message || "Nao foi possivel carregar metricas de feedback."
      );
    }
  }, []);

  useEffect(() => {
    loadMetrics();
  }, [loadMetrics]);

  const handleAnalyze = async (text) => {
    setLoadingAnalyze(true);
    setError("");
    setCurrentVote(null);

    try {
      const data = await analyzeText(text);
      setResult(data);
      await Promise.all([loadHistory(filter), loadTrends(trendDays)]);
    } catch (requestError) {
      setError(
        requestError.message || "Nao foi possivel analisar o texto informado."
      );
    } finally {
      setLoadingAnalyze(false);
    }
  };

  const handleFeedback = async (vote) => {
    if (!result?.id || loadingFeedback) {
      return;
    }
    setLoadingFeedback(true);
    setError("");
    try {
      await submitFeedback(result.id, vote);
      setCurrentVote(vote);
      await loadMetrics();
    } catch (requestError) {
      setError(requestError.message || "Nao foi possivel registrar feedback.");
    } finally {
      setLoadingFeedback(false);
    }
  };

  return (
    <div className="app app-shell">
      <Header />
      <main className="main-content">
        <SearchBar onAnalyze={handleAnalyze} loading={loadingAnalyze} />
        {error && <p className="error-message global-error">{error}</p>}
        <section className="kpi-grid">
          <article className="kpi-card">
            <span>Analises exibidas</span>
            <strong>{kpis.totalHistory}</strong>
          </article>
          <article className="kpi-card">
            <span>Confianca media</span>
            <strong>{kpis.avgConfidence}%</strong>
          </article>
          <article className="kpi-card">
            <span>Taxa positiva</span>
            <strong>{kpis.positiveRate}%</strong>
          </article>
          <article className="kpi-card">
            <span>Volume no periodo</span>
            <strong>{kpis.trendVolume}</strong>
          </article>
          <article className="kpi-card">
            <span>Total de feedbacks</span>
            <strong>{metrics.total_feedbacks}</strong>
          </article>
          <article className="kpi-card">
            <span>Taxa de acerto percebido</span>
            <strong>{Math.round(metrics.like_rate)}%</strong>
          </article>
        </section>
        <section className="feedback-breakdown-section">
          <div className="feedback-breakdown-header">
            <h2>Qualidade percebida por classe</h2>
            <p>Comparativo de feedback de acerto/erro por sentimento previsto.</p>
          </div>
          <div className="feedback-breakdown-grid">
            {metrics.by_label?.map((item) => (
              <article key={item.label} className="feedback-breakdown-card">
                <div className="feedback-breakdown-top">
                  <strong className={`sentiment-tag sentiment-${item.label}`}>
                    {item.label}
                  </strong>
                  <span>{Math.round(item.like_rate)}% de acerto</span>
                </div>
                <p>Total feedbacks: {item.total_feedbacks}</p>
                <p>👍 {item.likes} • 👎 {item.dislikes}</p>
              </article>
            ))}
          </div>
        </section>
        <ResultCard
          result={result}
          onFeedback={handleFeedback}
          feedbackLoading={loadingFeedback}
          activeVote={currentVote}
        />
        <TrendDashboard
          points={trendPoints}
          days={trendDays}
          onDaysChange={setTrendDays}
          loading={loadingTrends}
        />
        <HistoryList
          items={history}
          filter={filter}
          onFilterChange={setFilter}
          loading={loadingHistory}
        />
      </main>
      <Footer />
    </div>
  );
};

export default Home;
