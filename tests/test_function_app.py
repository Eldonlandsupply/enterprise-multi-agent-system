import azure.functions as func
import pytest

import function_app
from src.webhook_gateway.errors import WebhookError


def request(*, body=b"", params=None):
    return func.HttpRequest(
        method="POST",
        url="https://example.com/api/webhooks/onedrive",
        headers={},
        params=params or {},
        route_params={},
        body=body,
    )


def test_onedrive_subscription_validation_returns_exact_plain_text():
    response = function_app.onedrive_webhook(
        request(params={"validationToken": "opaque token+value"})
    )

    assert response.status_code == 200
    assert response.get_body() == b"opaque token+value"
    assert response.mimetype == "text/plain"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Frame-Options"] == "DENY"


@pytest.mark.parametrize("token", ["", "bad\r\ntoken", "x" * 4097])
def test_onedrive_subscription_validation_rejects_unsafe_tokens(token):
    response = function_app.onedrive_webhook(request(params={"validationToken": token}))

    assert response.status_code == 400
    assert b"invalid_validation_token" in response.get_body()


def test_body_limit_rejects_oversized_event(monkeypatch):
    monkeypatch.setenv("MAX_WEBHOOK_BYTES", "2")

    with pytest.raises(WebhookError) as exc_info:
        function_app._body(request(body=b"123"))

    assert exc_info.value.status_code == 413


def test_json_error_responses_include_security_headers():
    response = function_app._json_response({"status": "ready"}, 200)

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "default-src 'none'" in response.headers["Content-Security-Policy"]
