import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { quizEmails, signals } from '../data.js';
import { loadProgress, startNewRound } from '../progress.js';
import PageTitle from '../components/PageTitle.jsx';

export default function QuizSummaryPage() {
  const navigate = useNavigate();
  const [progress] = useState(loadProgress);
  const finished = progress.answered.length >= quizEmails.length;

  function handleRestart() {
    startNewRound(progress);
    navigate('/practicar');
  }

  return (
    <section>
      <PageTitle>Resumen</PageTitle>
      <p className="lead">
        {finished
          ? 'Ha terminado esta ronda de 10 correos. Aquí puede ver sus aciertos por señal desde que empezó a practicar.'
          : `Lleva ${progress.answered.length} de ${quizEmails.length} correos.`}
      </p>
      <ul className="summary-list">
        {signals.map((signal) => {
          const times = progress.correct_by_signal[signal.id] ?? 0;
          return (
            <li key={signal.id}>
              <Link className="text-link" to={`/senales/${signal.id}`}>{signal.name}</Link>
              <span>
                {times === 0 && 'Ningún acierto'}
                {times === 1 && '1 acierto'}
                {times > 1 && `${times} aciertos`}
              </span>
            </li>
          );
        })}
      </ul>
      <p className="hint">Este avance solo se guarda en este dispositivo.</p>
      <div className="home-actions">
        {finished ? (
          <button className="button button-primary" type="button" onClick={handleRestart}>
            Volver a practicar
          </button>
        ) : (
          <Link className="button button-primary" to="/practicar">Seguir practicando</Link>
        )}
        <Link className="button button-secondary" to="/senales">Repasar las señales</Link>
      </div>
    </section>
  );
}
