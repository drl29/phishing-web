import pytest
from fastapi.testclient import TestClient

from app.main import MAX_LENGTH, app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_returns_findings_and_signals(client):
    text = "Estimado cliente, su cuenta será bloqueada en 24 horas..."
    response = client.post("/api/analyze", json={"text": text})
    assert response.status_code == 200
    body = response.json()
    assert body["signals"] == ["generic_greeting", "urgency"]
    first = body["findings"][0]
    assert first == {"signal_id": "generic_greeting", "start": 0, "end": 16, "excerpt": "Estimado cliente"}
    assert body["findings"][1] == {
        "signal_id": "urgency", "start": 18, "end": 54,
        "excerpt": "su cuenta será bloqueada en 24 horas",
    }
    for finding in body["findings"]:
        assert text[finding["start"]:finding["end"]] == finding["excerpt"]


def test_analyze_without_signals(client):
    response = client.post("/api/analyze", json={"text": "Hola, Carmen: nos vemos el lunes."})
    assert response.status_code == 200
    assert response.json() == {"findings": [], "signals": []}


@pytest.mark.parametrize("text", ["", "   \n  "])
def test_empty_text_is_rejected(client, text):
    assert client.post("/api/analyze", json={"text": text}).status_code == 422


def test_text_at_the_maximum_length_is_accepted(client):
    assert client.post("/api/analyze", json={"text": "a" * MAX_LENGTH}).status_code == 200


def test_text_longer_than_the_maximum_is_rejected(client):
    response = client.post("/api/analyze", json={"text": "a" * (MAX_LENGTH + 1)})
    assert response.status_code == 422
    assert "10000" in response.json()["detail"]


def test_missing_text_is_rejected(client):
    assert client.post("/api/analyze", json={}).status_code == 422


def test_the_response_does_not_contain_the_whole_email(client):
    text = "Hola. Texto privado que no es una señal. Último aviso."
    body = client.post("/api/analyze", json={"text": text}).json()
    assert all("Texto privado" not in finding["excerpt"] for finding in body["findings"])
