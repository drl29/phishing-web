import pytest


def signals_in(analyzer, text: str) -> list[str]:
    return analyzer.analyze(text).signals


# urgency

@pytest.mark.parametrize("text", [
    "Su cuenta será bloqueada en 24 horas si no verifica sus datos.",
    "ÚLTIMO AVISO: revise su cuenta.",
    "Si no paga en 48 horas, el paquete será devuelto.",
    "Su suscripción será cancelada hoy si no lo soluciona.",
    "Su contraseña caduca hoy.",
    "Responda hoy mismo o su acceso quedará suspendido.",
])
def test_urgency_detects(analyzer, text):
    assert "urgency" in signals_in(analyzer, text)


@pytest.mark.parametrize("text", [
    "La reunión es el lunes a las 18:00.",
    "Asunto urgente: llámame cuando puedas.",
    "Su tarjeta caduca el 30 de noviembre. Le enviaremos la nueva.",
    "El plazo de matrícula termina el día 15.",
])
def test_urgency_does_not_detect(analyzer, text):
    assert "urgency" not in signals_in(analyzer, text)


def test_urgency_known_false_positive(analyzer):
    text = "Si no presenta la declaración en 5 días, se aplicará un recargo."
    assert "urgency" in signals_in(analyzer, text)


def test_urgency_known_false_negative(analyzer):
    assert "urgency" not in signals_in(analyzer, "Le agradeceríamos una respuesta hoy.")


# ssensitive data

@pytest.mark.parametrize("text", [
    "Confirme su contraseña para continuar.",
    "Introduzca el código SMS que ha recibido.",
    "Verifique su número de tarjeta y el CVV.",
    "Para recibir el ingreso, confirme su número de cuenta y el PIN de su tarjeta.",
    "Envíe una foto de su DNI.",
    "Actualice los datos de su tarjeta en el enlace.",
    "Confirma tu contraseña para continuar.",
    "Actualiza tus datos de pago para seguir viendo.",
    "Introduce el código SMS que has recibido.",
])
def test_sensitive_data_detects(analyzer, text):
    assert "sensitive_data" in signals_in(analyzer, text)


@pytest.mark.parametrize("text", [
    "Nunca le pediremos su contraseña por correo.",
    "Recuerde que nunca le pediremos su PIN ni sus claves.",
    "Nunca le pediremos que introduzca su contraseña en un enlace.",
    "Su banco jamás le pedirá que confirme el PIN por correo.",
    "Indique su nombre para la entrega.",
    "Confirme su asistencia a la reunión.",
])
def test_sensitive_data_does_not_detect(analyzer, text):
    assert "sensitive_data" not in signals_in(analyzer, text)


def test_sensitive_data_known_false_positive(analyzer):
    text = "Ha pedido cambiar su clave. Introduzca su nueva contraseña en la página."
    assert "sensitive_data" in signals_in(analyzer, text)


def test_sensitive_data_known_false_negative(analyzer):
    assert "sensitive_data" not in signals_in(analyzer, "Acceda para verificar su identidad.")


# link 

@pytest.mark.parametrize("text", [
    "Entre en http://185.24.76.10/acceso para continuar.",
    "Siga su envío en bit.ly/paquete-2291",
    "Acceda a www.bbva-seguridad-clientes.top ahora.",
    "Más información en https://correos.es.entrega-segura.com/pago",
    "Vea la oferta en ofertas-hoy.xyz",
])
def test_suspicious_link_detects(analyzer, text):
    assert "suspicious_link" in signals_in(analyzer, text)


@pytest.mark.parametrize("text", [
    "Puede consultarlo en www.correos.es o en su oficina.",
    "Visite https://www.bbva.es/personas.html",
    "Escríbanos a atencion@bbva-seguridad-clientes.top", 
    "Le adjuntamos el archivo factura.pdf",
    "Orange.Tu factura ya está disponible.", 
    "Hola Diego.Gracias por tu pedido.Un saludo",
    "Su cita es a las 9.15 en sergas.gal",
    "Pulse aquí para ver su pedido.",
])
def test_suspicious_link_does_not_detect(analyzer, text):
    assert "suspicious_link" not in signals_in(analyzer, text)


def test_suspicious_link_known_false_positive(analyzer):
    assert "suspicious_link" in signals_in(analyzer, "Vea las fotos del viaje en bit.ly/fotos-excursion")


def test_suspicious_link_known_false_negative(analyzer):
    assert "suspicious_link" not in signals_in(analyzer, "Entre en www.atencion-online.com")


@pytest.mark.parametrize("text, link", [
    ("Acceda a www.bbva-seguridad-clientes.top.", "www.bbva-seguridad-clientes.top"),
    ("Pulse (https://bit.ly/abc), por favor.", "https://bit.ly/abc"),
    ("Enlace:www.premios.xyz/ganador", "www.premios.xyz/ganador"),
    ("«ofertas-hoy.click»", "ofertas-hoy.click"),
])
def test_suspicious_link_highlights_only_the_link(analyzer, text, link):
    findings = [f for f in analyzer.analyze(text).findings if f.signal_id == "suspicious_link"]
    assert [f.excerpt for f in findings] == [link]


def test_a_strange_long_text_does_not_block_the_analyser(analyzer):
    import time
    for text in ("a-" * 5000, "a." * 5000, "www." + "a" * 9990):
        started = time.perf_counter()
        analyzer.analyze(text)
        assert time.perf_counter() - started < 0.5


# generic

@pytest.mark.parametrize("text", [
    "Estimado cliente: hemos detectado un problema.",
    "Querido usuario, tenemos novedades.",
    "Estimado/a cliente:\n\nNo hemos podido entregar su paquete.",
    "Hola. Estimada clienta, gracias por su compra.",
])
def test_generic_greeting_detects(analyzer, text):
    assert "generic_greeting" in signals_in(analyzer, text)


@pytest.mark.parametrize("text", [
    "Estimada María: le recordamos su cita.",
    "Hola, Antonio: su tarjeta se renueva este mes.",
    "Le escribimos por su pedido. " * 4 + "Estimado cliente, gracias.",
])
def test_generic_greeting_does_not_detect(analyzer, text):
    assert "generic_greeting" not in signals_in(analyzer, text)


def test_generic_greeting_known_false_positive(analyzer):
    # A legitimate newsletter.
    text = "Estimado cliente: ya tiene las ofertas de la semana."
    assert "generic_greeting" in signals_in(analyzer, text)


# money

@pytest.mark.parametrize("text", [
    "Hacienda le sale a devolver 154,30 €.",
    "¡Enhorabuena! Ha ganado un premio de 500 €.",
    "Abone la tasa de aduana de 2,99 € para recibir su paquete.",
    "Pague solo 1,99 € y recibirá su pedido.",
    "Confirma tu dirección y paga 1,79€ de gastos.",
    "Ha sido seleccionado en nuestro sorteo. Reclame su premio.",
])
def test_unexpected_money_detects(analyzer, text):
    assert "unexpected_money" in signals_in(analyzer, text)


@pytest.mark.parametrize("text", [
    "Su factura de octubre es de 59,20 € y se cargará el día 5.",
    "El menú del día cuesta 12,50 €.",
    "Gracias por su pedido de 34,90 €.",
    "Con la paga extra de 1.200,00 € haremos el viaje.",
])
def test_unexpected_money_does_not_detect(analyzer, text):
    assert "unexpected_money" not in signals_in(analyzer, text)


def test_unexpected_money_known_false_negative(analyzer):
    assert "unexpected_money" not in signals_in(analyzer, "Tenemos un regalo esperándole.")

# the rules

def test_a_rule_without_find_cannot_be_created():
    from app.domain.rules import DetectionRule

    class BrokenRule(DetectionRule):
        def buscar(self, text):
            return []

    with pytest.raises(TypeError):
        BrokenRule()




# the analyser

def test_findings_point_to_the_original_text(analyzer):
    text = "Estimado cliente: Su cuenta SERÁ bloqueada en 24 horas."
    for finding in analyzer.analyze(text).findings:
        assert text[finding.start:finding.end] == finding.excerpt


def test_overlapping_matches_of_one_signal_are_merged(analyzer):
    text = "Último aviso: su cuenta será bloqueada en 24 horas, de lo contrario será cerrada hoy."
    urgency = [f for f in analyzer.analyze(text).findings if f.signal_id == "urgency"]
    for first, second in zip(urgency, urgency[1:]):
        assert first.end < second.start


def test_a_clean_email_has_no_signals(analyzer):
    text = "Hola, Carmen: la reunión informativa es el lunes a las 18:00. Un saludo."
    result = analyzer.analyze(text)
    assert result.findings == []
    assert result.signals == []


def test_development_emails(analyzer, examples):
    """In the development set, the analyser finds every annotated signal of
    the phishing emails and nothing in the legitimate ones."""
    annotated: dict[str, set[str]] = {}
    for annotation in examples["annotations"]:
        annotated.setdefault(annotation["email_id"], set()).add(annotation["signal_id"])
    for email in examples["emails"]:
        if email["set"] != "development":
            continue
        found = set(analyzer.analyze(email["body"]).signals)
        if email["label"] == "phishing":
            assert annotated.get(email["id"], set()) <= found, email["id"]
        if email["label"] == "legitimate":
            assert found == set(), email["id"]
