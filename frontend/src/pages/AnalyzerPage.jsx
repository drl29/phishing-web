import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { analyzeEmail, MAX_LENGTH } from '../api.js';
import PageTitle from '../components/PageTitle.jsx';

const MIN_LENGTH = 20;

function CopyHelp() {
  return (
    <details className="copy-help">
      <summary>¿Cómo copio el texto de un correo?</summary>
      <ol>
        <li>Abra el correo y mantenga el dedo sobre el texto hasta que aparezca «Seleccionar todo».</li>
        <li>Pulse «Seleccionar todo» y después «Copiar».</li>
        <li>Vuelva a esta página, mantenga el dedo sobre el cuadro y pulse «Pegar».</li>
      </ol>
    </details>
  );
}

function ServiceUnavailable() {
  return (
    <div className="notice notice-warning" role="alert">
      <h2>No hemos podido comprobar el correo</h2>
      <p>
        El servicio no responde ahora mismo. Su texto sigue en el cuadro: espere un minuto y pulse
        «Comprobar» otra vez.
      </p>
      <p>
        Mientras tanto, no pulse ningún enlace del correo ni conteste. Si tiene dudas, llame a la
        organización por su teléfono oficial.
      </p>
    </div>
  );
}

export default function AnalyzerPage() {
  const navigate = useNavigate();
  const [text, setText] = useState('');
  const [error, setError] = useState('');
  const [isChecking, setIsChecking] = useState(false);
  const [serviceDown, setServiceDown] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const clean = text.trim();
    if (clean.length < MIN_LENGTH) {
      setError('El texto está vacío o es muy corto. Pegue el correo completo, por favor.');
      return;
    }
    if (clean.length > MAX_LENGTH) {
      setError('El texto es demasiado largo. Pegue solo el mensaje del correo, sin los correos anteriores.');
      return;
    }
    setError('');
    setServiceDown(false);
    setIsChecking(true);
    try {
      const result = await analyzeEmail(clean);
      navigate('/comprobar/resultado', { state: { text: clean, result } });
    } catch {
      setServiceDown(true);
    } finally {
      setIsChecking(false);
    }
  }

  return (
    <section>
      <PageTitle>Comprobar un correo</PageTitle>
      <form onSubmit={handleSubmit} noValidate>
        <label className="field-label" htmlFor="email-text">
          Pegue aquí el texto del correo
        </label>
        <textarea
          id="email-text"
          className="email-input"
          rows={9}
          value={text}
          onChange={(event) => setText(event.target.value)}
          aria-describedby={error ? 'email-error' : undefined}
          aria-invalid={error ? 'true' : undefined}
        />
        {error && (
          <p id="email-error" className="error" role="alert">
            {error}
          </p>
        )}
        {serviceDown && <ServiceUnavailable />}
        <CopyHelp />
        <button className="button button-primary" type="submit" disabled={isChecking}>
          {isChecking ? 'Comprobando…' : 'Comprobar'}
        </button>
        {isChecking && (
          <p className="hint" role="status">
            Si es la primera vez en un rato, puede tardar hasta un minuto.
          </p>
        )}
      </form>
      <p className="hint">El texto solo se usa para comprobarlo. No lo guardamos.</p>
    </section>
  );
}