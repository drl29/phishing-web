import { Link, Navigate, useParams } from 'react-router-dom';
import { getSignal } from '../data.js';
import PageTitle from '../components/PageTitle.jsx';
import Recommendation from '../components/Recommendation.jsx';

export default function SignalDetailPage() {
  const { id } = useParams();
  const signal = getSignal(id);
  if (!signal) {
    return <Navigate to="/senales" replace />;
  }

  return (
    <section>
      <PageTitle>{signal.name}</PageTitle>
      <p className="lead">{signal.explanation}</p>

      <h2>Un ejemplo</h2>
      <blockquote className="example">{signal.example}</blockquote>

      <Recommendation>
        <p>{signal.recommendation}</p>
      </Recommendation>

      <h2>Qué puede reconocer esta página y qué no</h2>
      <p>{signal.limitations}</p>
      <details className="copy-help">
        <summary>Ver los detalles</summary>
        <dl className="boundaries">
          <dt>Qué reconoce</dt>
          <dd>{signal.detects}</dd>
          <dt>Qué no reconoce</dt>
          <dd>{signal.does_not_detect}</dd>
          <dt>Cuándo avisa sin motivo</dt>
          <dd>{signal.known_false_positives}</dd>
          <dt>Cuándo se le escapa</dt>
          <dd>{signal.known_false_negatives}</dd>
        </dl>
      </details>

      <Link className="button button-secondary" to="/senales">Ver todas las señales</Link>
    </section>
  );
}
