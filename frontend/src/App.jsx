import { useEffect } from 'react';
import { Link, NavLink, Route, Routes, useLocation } from 'react-router-dom';
import { wakeUpApi } from './api.js';
import HomePage from './pages/HomePage.jsx';
import AnalyzerPage from './pages/AnalyzerPage.jsx';
import ResultPage from './pages/ResultPage.jsx';
import QuizPage from './pages/QuizPage.jsx';
import QuizSummaryPage from './pages/QuizSummaryPage.jsx';
import SignalsPage from './pages/SignalsPage.jsx';
import SignalDetailPage from './pages/SignalDetailPage.jsx';
import PrivacyPage from './pages/PrivacyPage.jsx';

export default function App() {
  const location = useLocation();

  useEffect(() => {
    wakeUpApi();
  }, []);

  useEffect(() => {
    window.scrollTo(0, 0);
    document.querySelector('h1')?.focus();
  }, [location.pathname]);

  return (
    <div className="app">
      <a className="skip-link" href="#contenido">Saltar al contenido</a>
      <header className="header">
        <nav className="nav" aria-label="Principal">
          <NavLink to="/" end>Inicio</NavLink>
          <NavLink to="/comprobar">Comprobar</NavLink>
          <NavLink to="/practicar">Practicar</NavLink>
          <NavLink to="/senales">Señales</NavLink>
        </nav>
      </header>
      <main id="contenido" className="main">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/comprobar" element={<AnalyzerPage />} />
          <Route path="/comprobar/resultado" element={<ResultPage />} />
          <Route path="/practicar" element={<QuizPage />} />
          <Route path="/practicar/resumen" element={<QuizSummaryPage />} />
          <Route path="/senales" element={<SignalsPage />} />
          <Route path="/senales/:id" element={<SignalDetailPage />} />
          <Route path="/privacidad" element={<PrivacyPage />} />
          <Route path="*" element={<HomePage />} />
        </Routes>
      </main>
      <footer className="footer">
        <Link to="/privacidad">Privacidad</Link>
        <span>Gratis · Sin registro · No guardamos sus correos</span>
      </footer>
    </div>
  );
}
