import { Link, Navigate, useLocation } from 'react-router-dom';
import { getSignal } from '../data.js';
import HighlightedText from '../components/HighlightedText.jsx';
import PageTitle from '../components/PageTitle.jsx';
import Recommendation from '../components/Recommendation.jsx';
import SignalCard from '../components/SignalCard.jsx';

function NoSignalsResult() {
  return (
    <div className="recommendation">
      <h2>No hemos encontrado señales</h2>
      <p>
        <strong>Esto no significa que el correo sea seguro.</strong> Esta página solo reconoce
        cinco señales, y algunos fraudes no tienen ninguna.
      </p>
      <h2>Qué hacer ahora</h2>
      <p>
        Si tiene dudas, no pulse ningún enlace ni conteste al correo. Llame a la organización por
        su teléfono oficial o entre usted mismo en su página de siempre.
      </p>
    </div>
  );
}

export default function ResultPage() {
  const { state } = useLocation();
  if (!state?.result) {
    return <Navigate to="/comprobar" replace />;
  }
  const { text, result } = state;
  const hasSignals = result.findings.length > 0;

  return (
    <section aria-live="polite">
      <PageTitle>Resultado</PageTitle>
      {hasSignals ? (
        <>
          <p className="lead">
            {result.signals.length === 1
              ? 'Hemos encontrado 1 señal de fraude. Está marcada en el texto.'
              : `Hemos encontrado ${result.signals.length} señales de fraude. Están marcadas en el texto.`}
          </p>
          <div className="email-box">
            <HighlightedText text={text} marks={result.findings} />
          </div>
          <h2>Señales encontradas</h2>
          {result.signals.map((id) => {
            const signal = getSignal(id);
            const excerpts = result.findings.filter((f) => f.signal_id === id).map((f) => f.excerpt);
            return signal ? <SignalCard key={id} signal={signal} excerpts={excerpts} /> : null;
          })}
          <Recommendation>
            <ul>
              {result.signals.map((id) => (
                <li key={id}>{getSignal(id)?.recommendation}</li>
              ))}
            </ul>
            <p>
              Estas señales no prueban que sea un fraude, pero son motivo para desconfiar.
            </p>
          </Recommendation>
        </>
      ) : (
        <NoSignalsResult />
      )}
      <Link className="button button-secondary" to="/comprobar">Comprobar otro correo</Link>
    </section>
  );
}