import hashlib
import hmac

from fastapi.testclient import TestClient

from app.main import app
from app.utils import security

client = TestClient(app)


def sign(secret, body):
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_valid_signature(monkeypatch):
    monkeypatch.setattr(security, "WEBHOOK_SECRET", "topsecret")
    body = b'{"action": "opened"}'
    assert security.verify_signature(body, sign("topsecret", body)) is True


def test_wrong_signature(monkeypatch):
    monkeypatch.setattr(security, "WEBHOOK_SECRET", "topsecret")
    assert security.verify_signature(b"{}", "sha256=bad") is False


def test_missing_secret(monkeypatch):
    monkeypatch.setattr(security, "WEBHOOK_SECRET", None)
    assert security.verify_signature(b"{}", "sha256=abc") is False


def test_webhook_rejects_bad_signature():
    r = client.post("/webhook", content=b"{}",
                    headers={"X-Hub-Signature-256": "sha256=bad", "X-GitHub-Event": "ping"})
    assert r.status_code == 401


def test_webhook_answers_ping(monkeypatch):
    monkeypatch.setattr(security, "WEBHOOK_SECRET", "topsecret")
    body = b'{"zen": "hi"}'
    r = client.post("/webhook", content=body,
                    headers={"X-Hub-Signature-256": sign("topsecret", body), "X-GitHub-Event": "ping"})
    assert r.status_code == 200
    assert r.json() == {"message": "pong"}


def test_webhook_ignores_other_events(monkeypatch):
    monkeypatch.setattr(security, "WEBHOOK_SECRET", "topsecret")
    body = b"{}"
    r = client.post("/webhook", content=body,
                    headers={"X-Hub-Signature-256": sign("topsecret", body), "X-GitHub-Event": "push"})
    assert r.json() == {"ignored": "event push"}


def test_webhook_rejects_malformed_payload(monkeypatch):
    monkeypatch.setattr(security, "WEBHOOK_SECRET", "topsecret")
    body = b"not json"
    r = client.post("/webhook", content=body,
                    headers={"X-Hub-Signature-256": sign("topsecret", body), "X-GitHub-Event": "pull_request"})
    assert r.status_code == 400