import requests
from tenacity import wait_none

from services.ecommerce_service import EcommerceService
from utils.logger_config import LoggerConfig
from utils.retry import is_retryable, should_retry_request


def _http_error(status_code: int) -> requests.HTTPError:
    resp = requests.Response()
    resp.status_code = status_code
    return requests.HTTPError(response=resp)


def test_is_retryable_handles_non_ok_response_truthiness():
    # requests.Response.__bool__ is False for status >= 400
    assert is_retryable(_http_error(500)) is True
    assert is_retryable(_http_error(503)) is True
    assert is_retryable(_http_error(400)) is False
    assert is_retryable(_http_error(401)) is False
    assert is_retryable(_http_error(404)) is False
    assert is_retryable(requests.ConnectionError("down")) is True
    assert is_retryable(requests.Timeout("slow")) is True
    assert is_retryable(ValueError("bad")) is False


def test_should_retry_request_methods_and_idempotency_key():
    for method in ("GET", "get", "HEAD", "OPTIONS"):
        assert should_retry_request(method) is True

    for method in ("POST", "PUT", "PATCH", "DELETE"):
        assert should_retry_request(method) is False

    assert should_retry_request("POST", {"Idempotency-Key": "abc-123"}) is True
    assert should_retry_request("PUT", {"idempotency-key": "pay-456"}) is True
    assert should_retry_request("POST", {"Idempotency-Key": ""}) is False


def _make_service() -> EcommerceService:
    svc = EcommerceService(LoggerConfig())
    svc.base_url = "https://example.test"
    return svc


def test_non_idempotent_writes_are_not_retried(monkeypatch):
    svc = _make_service()
    monkeypatch.setattr(svc._send_with_retry.retry, "wait", wait_none())

    for method, path in (
        ("POST", "/place-orders"),
        ("PUT", "/razorpay/order"),
        ("POST", "/razorpay/capture-a-payment"),
        ("PATCH", "/orders/1"),
        ("DELETE", "/orders/1"),
    ):
        calls = []

        def fake_request(**kwargs):
            calls.append(kwargs["method"])
            raise requests.Timeout("timed out")

        monkeypatch.setattr(requests, "request", fake_request)
        try:
            svc.request(method, path, payload={"a": 1})
        except requests.Timeout:
            pass
        assert calls == [method], f"{method} {path} should not retry"


def test_safe_get_and_idempotent_post_retry_on_5xx(monkeypatch):
    svc = _make_service()
    monkeypatch.setattr(svc._send_with_retry.retry, "wait", wait_none())

    for method, path, headers in (
        ("GET", "/my-orders", None),
        ("POST", "/place-orders", {"Idempotency-Key": "key-1"}),
    ):
        calls = []

        def fake_request(**kwargs):
            calls.append(kwargs["method"])
            resp = requests.Response()
            resp.status_code = 502 if len(calls) == 1 else 200
            resp._content = b'{"ok": true}'
            return resp

        monkeypatch.setattr(requests, "request", fake_request)
        out = svc.request(method, path, headers=headers)
        assert out == {"ok": True}
        assert len(calls) == 2
