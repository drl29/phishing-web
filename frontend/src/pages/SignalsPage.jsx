import { Link } from 'react-router-dom';
import { signals } from '../data.js';
import PageTitle from '../components/PageTitle.jsx';
import { WarningIcon } from '../components/SignalCard.jsx';

export default function SignalsPage() {
  return (
    <section>
      <PageTitle>Señales de fraude</PageTitle>
      <p className="lead">
        Estas son las cinco señales que enseña y reconoce esta página. Pulse una para ver un
        ejemplo y qué hacer.
      </p>
      <ul className="signal-list">
        {signals.map((signal) => (
          <li key={signal.id}>
            <Link className="signal-list-item" to={`/senales/${signal.id}`}>
              <WarningIcon />
              <span>
                <strong>{signal.name}</strong>
                <span>{signal.short_explanation}</span>
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
