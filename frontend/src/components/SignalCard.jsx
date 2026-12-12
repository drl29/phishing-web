import { Link } from 'react-router-dom';

export function WarningIcon() {
  return (
    <svg className="signal-icon" viewBox="0 0 24 24" width="28" height="28" aria-hidden="true">
      <path d="M12 3 2 20h20L12 3Z" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" />
      <path d="M12 10v5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      <circle cx="12" cy="17.5" r="1.2" fill="currentColor" />
    </svg>
  );
}

export default function SignalCard({ signal, excerpts = [] }) {
  return (
    <article className="signal-card">
      <h3 className="signal-card-title">
        <WarningIcon />
        {signal.name}
      </h3>
      <p>{signal.short_explanation}</p>
      {excerpts.length > 0 && (
        <ul className="signal-excerpts">
          {excerpts.map((excerpt, index) => (
            <li key={index}>«{excerpt}»</li>
          ))}
        </ul>
      )}
      <Link className="text-link" to={`/senales/${signal.id}`}>
        Saber más sobre esta señal
      </Link>
    </article>
  );
}
