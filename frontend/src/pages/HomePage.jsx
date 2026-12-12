import { Link } from 'react-router-dom';
import PageTitle from '../components/PageTitle.jsx';

export default function HomePage() {
  return (
    <section className="home">
      <PageTitle>¿Le ha llegado un correo extraño?</PageTitle>
      <p className="lead">
        Aquí puede comprobar si un correo tiene señales de fraude y aprender a reconocerlas.
      </p>
      <div className="home-actions">
        <Link className="button button-primary" to="/comprobar">Comprobar un correo</Link>
        <Link className="button button-secondary" to="/practicar">Practicar</Link>
      </div>
      <p className="reassurance">Es gratis, no hace falta registrarse y no guardamos sus correos.</p>
    </section>
  );
}
