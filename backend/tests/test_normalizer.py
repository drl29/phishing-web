from app.domain.models import Span
from app.domain.normalizer import TextNormalizer


def test_lowercases_and_removes_accents():
    normalized = TextNormalizer().normalize("Su cuenta SERÁ bloqueada. ¡Último aviso!")
    assert normalized.value == "su cuenta sera bloqueada. ¡ultimo aviso!"


def test_enye_is_treated_as_n():
    assert TextNormalizer().normalize("contraseña").value == "contrasena"


def test_a_span_maps_back_to_the_original_text():
    original = "Atención: será BLOQUEADA mañana."
    normalized = TextNormalizer().normalize(original)
    start = normalized.value.index("sera bloqueada")
    span = normalized.to_original(Span(start, start + len("sera bloqueada")))
    assert original[span.start:span.end] == "será BLOQUEADA"


def test_mapping_works_when_accents_are_separate_characters():
    original = "será bloqueada hoy"
    normalized = TextNormalizer().normalize(original)
    assert normalized.value == "sera bloqueada hoy"
    start = normalized.value.index("bloqueada")
    span = normalized.to_original(Span(start, start + len("bloqueada")))
    assert original[span.start:span.end] == "bloqueada"


def test_empty_text():
    normalized = TextNormalizer().normalize("")
    assert normalized.value == ""
    assert normalized.to_original(Span(0, 0)) == Span(0, 0)
