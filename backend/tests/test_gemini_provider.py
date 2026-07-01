import httpx
import pytest

from app.ai.providers.base import AIProviderError
from app.ai.providers.gemini import GeminiProvider


def _client_with_response(handler) -> httpx.Client:
    transport = httpx.MockTransport(handler)
    return httpx.Client(transport=transport, trust_env=False)


def test_no_api_key_raises_clear_error():
    provider = GeminiProvider(api_key=None, client=httpx.Client(trust_env=False))
    with pytest.raises(AIProviderError, match="No Gemini API key"):
        provider.generate_json("hello")


def test_successful_response_parses_json():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["x-goog-api-key"] == "fake-key"
        assert "generateContent" in str(request.url)
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {"content": {"parts": [{"text": '{"overview": "hi"}'}]}}
                ]
            },
        )

    provider = GeminiProvider(api_key="fake-key", client=_client_with_response(handler))
    result = provider.generate_json("some prompt")
    assert result == {"overview": "hi"}


def test_401_raises_key_rejected_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "invalid key"})

    provider = GeminiProvider(api_key="bad-key", client=_client_with_response(handler))
    with pytest.raises(AIProviderError, match="rejected"):
        provider.generate_json("prompt")


def test_429_raises_rate_limit_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": "rate limited"})

    provider = GeminiProvider(api_key="fake-key", client=_client_with_response(handler))
    with pytest.raises(AIProviderError, match="rate limit"):
        provider.generate_json("prompt")


def test_no_candidates_raises_blocked_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"candidates": [], "promptFeedback": {"blockReason": "SAFETY"}})

    provider = GeminiProvider(api_key="fake-key", client=_client_with_response(handler))
    with pytest.raises(AIProviderError, match="no candidates"):
        provider.generate_json("prompt")


def test_invalid_json_response_raises_clear_error():
    fake_body = {
        "candidates": [
            {"content": {"parts": [{"text": "not valid json {{"}]}}
        ]
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=fake_body)

    provider = GeminiProvider(api_key="fake-key", client=_client_with_response(handler))
    with pytest.raises(AIProviderError, match="wasn't valid JSON"):
        provider.generate_json("prompt")


def test_default_model_is_gemini_2_5_flash():
    provider = GeminiProvider(api_key="fake-key", client=httpx.Client(trust_env=False))
    assert provider.model == "gemini-2.5-flash"


def test_custom_model_override():
    provider = GeminiProvider(api_key="fake-key", model="gemini-1.5-flash", client=httpx.Client(trust_env=False))
    assert provider.model == "gemini-1.5-flash"


def test_default_client_ignores_broken_system_proxy_env(monkeypatch):
    # Regression test: some sandboxed/corporate environments set proxy env
    # vars httpx's older releases don't recognize (e.g. socks5h://), which
    # crashes httpx.Client() construction if trust_env isn't disabled.
    # GeminiProvider's default client must not inherit that.
    monkeypatch.setenv("ALL_PROXY", "socks5h://localhost:1")
    monkeypatch.setenv("HTTPS_PROXY", "socks5h://localhost:1")
    provider = GeminiProvider(api_key="fake-key")  # no client injected -- uses the default
    assert provider._client is not None
