import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Login.css";

const Login = () => {
  const [mode, setMode] = useState("login");
  const navigate = useNavigate();

  const handleLogin = (e) => {
    e.preventDefault();
    navigate("/home");
  };

  return (
    <div className="login-page">
      <div className="login-shell">
        <section className="login-form-panel">
          <div className="brand-row">
            <span className="brand-badge">SASENS IA</span>
            <small>Painel de analise de sentimentos</small>
          </div>

          <div className="auth-switch">
            <button
              type="button"
              className={mode === "login" ? "active" : ""}
              onClick={() => setMode("login")}
            >
              Login
            </button>
            <button
              type="button"
              className={mode === "register" ? "active" : ""}
              onClick={() => setMode("register")}
            >
              Criar conta
            </button>
          </div>

          {mode === "login" ? (
            <form className="auth-form" onSubmit={handleLogin}>
              <h1>Login</h1>
              <p className="auth-subtitle">
                Entre para acompanhar historico, confianca e tendencia dos sentimentos.
              </p>

              <label>
                Email
                <input type="email" placeholder="seuemail@dominio.com" required />
              </label>
              <label>
                Senha
                <input type="password" placeholder="Sua senha" required />
              </label>

              <button type="submit" className="primary-button">
                Entrar no painel
              </button>
              <button type="button" className="link-button">
                Esqueceu sua senha?
              </button>
            </form>
          ) : (
            <form className="auth-form">
              <h1>Criar conta</h1>
              <p className="auth-subtitle">
                Configure seu acesso para analisar mensagens e postagens.
              </p>

              <label>
                Nome
                <input type="text" placeholder="Seu nome completo" />
              </label>
              <label>
                Email
                <input type="email" placeholder="seuemail@dominio.com" />
              </label>
              <label>
                Senha
                <input type="password" placeholder="Crie uma senha segura" />
              </label>

              <button type="button" className="primary-button">
                Cadastrar
              </button>
            </form>
          )}
        </section>

        <aside className="login-visual-panel" aria-hidden="true">
          <div className="visual-card">
            <p className="visual-label">Visao geral</p>
            <h2>Menos poluicao, mais clareza</h2>
            <p>
              Design minimalista com foco na leitura e no acesso rapido ao painel
              principal de analise.
            </p>
            <div className="visual-stats">
              <div>
                <strong>3</strong>
                <span>Classes</span>
              </div>
              <div>
                <strong>24h</strong>
                <span>Historico</span>
              </div>
              <div>
                <strong>7-30d</strong>
                <span>Tendencias</span>
              </div>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
};

export default Login;
