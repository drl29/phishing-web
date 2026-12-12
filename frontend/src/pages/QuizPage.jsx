import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { annotationsOf, getSignal, quizEmails } from '../data.js';
import { loadProgress, recordAnswer } from '../progress.js';
import HighlightedText from '../components/HighlightedText.jsx';
import PageTitle from '../components/PageTitle.jsx';
import SignalCard from '../components/SignalCard.jsx';

function nextUnanswered(progress) {
  return quizEmails.find((email) => !progress.answered.includes(email.id)) ?? null;
}

function EmailCard({ email, children }) {
  return (
    <div className="email-box">
      <dl className="email-meta">
        <div>
          <dt>De:</dt>
          <dd>{email.sender}</dd>
        </div>
        <div>
          <dt>Asunto:</dt>
          <dd>{email.subject}</dd>
        </div>
      </dl>
      {children}
    </div>
  );
}

function QuizQuestion({ email, onAnswer }) {
  return (
    <>
      <EmailCard email={email}>
        <p className="email-text">{email.body}</p>
      </EmailCard>
      <h2 id="question">¿Confiaría en este correo?</h2>
      <div className="answer-buttons" role="group" aria-labelledby="question">
        <button className="button button-secondary" type="button" onClick={() => onAnswer(true)}>
          Sí, confiaría
        </button>
        <button className="button button-secondary" type="button" onClick={() => onAnswer(false)}>
          No, desconfiaría
        </button>
      </div>
    </>
  );
}

function QuizFeedback({ email, trusted, onNext, isLast }) {
  const annotations = annotationsOf(email.id);
  const signalIds = [...new Set(annotations.map((a) => a.signal_id))];
  const isPhishing = email.label === 'phishing';
  const wasCorrect = trusted !== isPhishing;

  return (
    <div aria-live="polite">
      <div className={wasCorrect ? 'feedback feedback-correct' : 'feedback feedback-wrong'}>
        <h2>{wasCorrect ? 'Bien visto' : 'Fíjese en esto'}</h2>
        <p>
          {isPhishing ? 'Este correo es un fraude.' : 'Este correo es legítimo.'}{' '}
          {!wasCorrect && 'No pasa nada: para eso sirve practicar.'}
        </p>
      </div>
      <EmailCard email={email}>
        <HighlightedText text={email.body} marks={annotations} />
      </EmailCard>
      <p className="lead">{email.feedback}</p>
      {signalIds.length > 0 && (
        <>
          <h2>Señales de este correo</h2>
          {signalIds.map((id) => (
            <SignalCard key={id} signal={getSignal(id)} />
          ))}
        </>
      )}
      <button className="button button-primary" type="button" onClick={onNext}>
        {isLast ? 'Ver el resumen' : 'Siguiente'}
      </button>
    </div>
  );
}

export default function QuizPage() {
  const navigate = useNavigate();
  const [progress, setProgress] = useState(loadProgress);
  const [email, setEmail] = useState(() => nextUnanswered(loadProgress()));
  const [trusted, setTrusted] = useState(null);

  if (!email) {
    return <Navigate to="/practicar/resumen" replace />;
  }

  const position = quizEmails.indexOf(email) + 1;

  function handleAnswer(userTrusts) {
    const isPhishing = email.label === 'phishing';
    const wasCorrect = userTrusts !== isPhishing;
    const signalIds = [...new Set(annotationsOf(email.id).map((a) => a.signal_id))];
    setProgress(recordAnswer(progress, email.id, wasCorrect && isPhishing, signalIds));
    setTrusted(userTrusts);
    window.scrollTo(0, 0);
  }

  function handleNext() {
    const next = nextUnanswered(progress);
    if (!next) {
      navigate('/practicar/resumen');
      return;
    }
    setEmail(next);
    setTrusted(null);
    window.scrollTo(0, 0);
  }

  return (
    <section>
      <PageTitle>Practicar</PageTitle>
      <p className="quiz-progress">
        Correo {position} de {quizEmails.length}
      </p>
      <progress className="quiz-bar" value={position} max={quizEmails.length} aria-label="Avance" />
      {trusted === null ? (
        <QuizQuestion email={email} onAnswer={handleAnswer} />
      ) : (
        <QuizFeedback
          email={email}
          trusted={trusted}
          onNext={handleNext}
          isLast={nextUnanswered(progress) === null}
        />
      )}
    </section>
  );
}
