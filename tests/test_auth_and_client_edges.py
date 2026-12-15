"""Tests des cas limites exhaustifs pour auth.py, client.py et catalog.py."""

from __future__ import annotations

import base64
import json
import logging
import socket
import time
from typing import Any
from unittest.mock import patch

import httpx
import pytest
import respx

from mcp_idhall import catalog
from mcp_idhall.auth import (
    IDhallAuthError,
    IDhallCredentials,
    _is_non_public_ip,
    decode_jwt_payload,
    get_active_transport,
    resolve_credentials,
    set_active_transport,
    validate_base_url,
)
from mcp_idhall.client import (
    IDhallAPIError,
    IDhallClient,
    _format_problem,
    _resolve_content_type,
    normalize_api_path,
)


def _make_jwt(payload: dict[str, Any]) -> str:
    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256"}).encode()).decode().rstrip("=")
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    return f"{header}.{body}.sig"


# ---------------------------------------------------------------------------
# auth.py — edge cases
# ---------------------------------------------------------------------------


def test_decode_jwt_payload_invalid_cases() -> None:
    with pytest.raises(IDhallAuthError, match="taille maximale"):
        decode_jwt_payload("a." + ("x" * 9000) + ".c")

    with pytest.raises(IDhallAuthError, match="JWT valide"):
        decode_jwt_payload("only-two.segments")

    with pytest.raises(IDhallAuthError, match="décoder le payload JWT"):
        decode_jwt_payload("hdr.!!!not-base64!!!.sig")

    arr_b64 = base64.urlsafe_b64encode(b"[1, 2, 3]").decode().rstrip("=")
    with pytest.raises(IDhallAuthError, match="objet JSON"):
        decode_jwt_payload(f"hdr.{arr_b64}.sig")

    with pytest.raises(IDhallAuthError, match="contrôle"):
        decode_jwt_payload("hdr.pay\r\nload.sig")


def test_auth_transport_and_ssrf_ipv6_and_dns_mock(monkeypatch: pytest.MonkeyPatch) -> None:
    set_active_transport("stdio")
    assert get_active_transport() == "stdio"

    for ip in ("::1", "fe80::1", "fc00::1", "100.64.1.2", "169.254.169.254", "127.0.0.1"):
        assert _is_non_public_ip(ip) is True
    assert _is_non_public_ip("8.8.8.8") is False

    monkeypatch.delenv("IDHALL_ALLOW_PRIVATE_NETWORKS", raising=False)
    monkeypatch.setenv("IDHALL_ALLOWED_HOSTS", "*.idhall.com,api.partner.org")

    # Identifiants intégrés, chemin, query ou fragment rejetés
    with pytest.raises(IDhallAuthError, match="identifiants"):
        validate_base_url("https://user:pass@example.idhall.com")
    with pytest.raises(IDhallAuthError, match="ni chemin"):
        validate_base_url("https://example.idhall.com/api/v1")
    with pytest.raises(IDhallAuthError, match="ni chemin"):
        validate_base_url("https://example.idhall.com?x=1")

    # DNS qui résout un domaine autorisé vers une IP privée -> bloqué par défaut
    fake_addr = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.5", 443))]
    with patch("mcp_idhall.auth.socket.getaddrinfo", return_value=fake_addr):
        with pytest.raises(IDhallAuthError, match="anti-SSRF"):
            validate_base_url("https://api.partner.org")

    # Autorisé uniquement avec IDHALL_ALLOW_PRIVATE_NETWORKS=true
    monkeypatch.setenv("IDHALL_ALLOW_PRIVATE_NETWORKS", "true")
    with patch("mcp_idhall.auth.socket.getaddrinfo", return_value=fake_addr):
        assert validate_base_url("https://api.partner.org") == "https://api.partner.org"

    # Erreur DNS (gaierror) tolérée sans faux négatif hors réseau privé
    monkeypatch.delenv("IDHALL_ALLOW_PRIVATE_NETWORKS", raising=False)
    with patch("mcp_idhall.auth.socket.getaddrinfo", side_effect=socket.gaierror("offline")):
        assert validate_base_url("https://api.partner.org") == "https://api.partner.org"
        assert validate_base_url("https://sub.idhall.com") == "https://sub.idhall.com"
        with pytest.raises(IDhallAuthError, match="non autorisé"):
            validate_base_url("https://unlisted.other.org")


def test_resolve_credentials_opt_ins_missing_iss_and_repr(monkeypatch: pytest.MonkeyPatch) -> None:
    tok = _make_jwt({"iss": "https://tenant-a.idhall.com", "sub": 11, "exp": int(time.time()) + 3600})
    creds = IDhallCredentials(token=tok, base_url="https://tenant-a.idhall.com")
    assert tok not in repr(creds)

    # HTTP env fallback opt-in
    set_active_transport("streamable-http")
    monkeypatch.setenv("IDHALL_API_TOKEN", tok)
    monkeypatch.setenv("MCP_ALLOW_ENV_TOKEN_IN_HTTP", "true")
    monkeypatch.delenv("IDHALL_BASE_URL", raising=False)
    with patch("mcp_idhall.auth.get_http_headers", return_value={}):
        resolved = resolve_credentials()
        assert resolved.base_url == "https://tenant-a.idhall.com"

    # Override X-IDhall-Base-Url opt-in
    monkeypatch.setenv("IDHALL_ALLOW_BASE_URL_OVERRIDE", "true")
    with patch(
        "mcp_idhall.auth.get_http_headers",
        return_value={
            "authorization": f"Bearer {tok}",
            "x-idhall-base-url": "https://tenant-b.idhall.com",
        },
    ):
        resolved2 = resolve_credentials()
        assert resolved2.base_url == "https://tenant-b.idhall.com"

    # JWT sans iss et sans IDHALL_BASE_URL -> erreur
    set_active_transport("stdio")
    tok_no_iss = _make_jwt({"sub": 11, "exp": int(time.time()) + 3600})
    monkeypatch.setenv("IDHALL_API_TOKEN", tok_no_iss)
    monkeypatch.delenv("IDHALL_BASE_URL", raising=False)
    with pytest.raises(IDhallAuthError, match="Impossible de déterminer"):
        resolve_credentials()

    # JWT sans iss avec IDHALL_BASE_URL -> OK
    monkeypatch.setenv("IDHALL_BASE_URL", "https://example.idhall.com")
    assert resolve_credentials().base_url == "https://example.idhall.com"


# ---------------------------------------------------------------------------
# client.py — edge cases
# ---------------------------------------------------------------------------


def test_client_helpers_content_type_problem_and_path() -> None:
    assert _resolve_content_type("doc.pdf", None) == "application/pdf"
    assert _resolve_content_type("unknown.zzzxxy", None) == "application/octet-stream"
    assert _resolve_content_type("a.bin", "text/plain") == "text/plain"
    with pytest.raises(ValueError, match="Type MIME invalide"):
        _resolve_content_type("a.bin", "text/plain\r\nX-Evil: 1")

    err_plain = _format_problem(500, "Plain text crash")
    assert err_plain.status_code == 500
    assert "Plain text crash" in str(err_plain)

    err_non_dict = _format_problem(400, '["a", "b"]')
    assert err_non_dict.status_code == 400

    with pytest.raises(ValueError, match="vide"):
        normalize_api_path("   ")
    with pytest.raises(ValueError, match="URL absolue"):
        normalize_api_path("//evil.com/api/v1/ideas")


@respx.mock
async def test_client_retries_redirects_non_json_audit_off_and_read_only_upload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tok = _make_jwt({"iss": "https://example.idhall.com", "sub": 88, "exp": int(time.time()) + 3600})
    creds = IDhallCredentials(token=tok, base_url="https://example.idhall.com", claims={"sub": 88})

    # 1. Retry 503 sur GET (idempotent) + Retry-After sur 429 (sleep mocké pour exécution instantanée)
    async def _no_sleep(_sec: float) -> None:
        return None

    monkeypatch.setattr("mcp_idhall.client.asyncio.sleep", _no_sleep)
    route_get = respx.get("https://example.idhall.com/api/v1/about").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "0"}),
            httpx.Response(503, text="Service Unavailable"),
            httpx.Response(200, text="plain-text-ok"),
        ]
    )
    client = IDhallClient(creds, max_retries=3)
    res = await client.request("GET", "/api/v1/about")
    assert route_get.call_count == 3
    assert res["status"] == 200 and res["text"] == "plain-text-ok"

    # 2. Redirection 302 non suivie (follow_redirects=False -> aucune requête vers evil.example)
    respx.get("https://example.idhall.com/api/v1/redirect").mock(
        return_value=httpx.Response(302, headers={"Location": "https://evil.example/steal"})
    )
    evil_route = respx.get("https://evil.example/steal").mock(return_value=httpx.Response(200))
    redir_res = await client.request("GET", "/api/v1/redirect")
    assert redir_res["status"] == 302
    assert evil_route.call_count == 0

    # 3. TimeoutException sur GET -> propagé proprement
    route_timeout = respx.get("https://example.idhall.com/api/v1/slow").mock(
        side_effect=httpx.ReadTimeout("timed out")
    )
    fast_client = IDhallClient(creds, max_retries=1)
    with pytest.raises(httpx.ReadTimeout):
        await fast_client.request("GET", "/api/v1/slow")
    assert route_timeout.call_count == 1

    # 4. MCP_AUDIT_LOG=false n'émet rien
    monkeypatch.setenv("MCP_AUDIT_LOG", "false")
    captured: list[str] = []

    class _Cap(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            captured.append(record.getMessage())

    audit_logger = logging.getLogger("mcp_idhall.audit")
    handler = _Cap()
    audit_logger.addHandler(handler)
    try:
        respx.get("https://example.idhall.com/api/v1/ping").mock(return_value=httpx.Response(204))
        assert await client.request("GET", "/api/v1/ping") == {"status": 204, "ok": True}
    finally:
        audit_logger.removeHandler(handler)
    assert captured == []

    # 5. upload_file bloqué en mode lecture seule et sur contenu vide
    monkeypatch.setenv("IDHALL_READ_ONLY", "true")
    with pytest.raises(IDhallAPIError) as exc_ro:
        await client.upload_file("/api/v1/plans/1/resources", filename="a.txt", content=b"hi")
    assert exc_ro.value.status_code == 403

    monkeypatch.delenv("IDHALL_READ_ONLY", raising=False)
    with pytest.raises(ValueError, match="vide"):
        await client.upload_file("/api/v1/plans/1/resources", filename="a.txt", content=b"")

    # 6. Épuisement 429 après max_retries + méthode HTTP non supportée
    respx.get("https://example.idhall.com/api/v1/throttled").mock(return_value=httpx.Response(429))
    exhaust_client = IDhallClient(creds, max_retries=1)
    with pytest.raises(IDhallAPIError) as exc_429:
        await exhaust_client.request("GET", "/api/v1/throttled")
    assert exc_429.value.status_code == 429

    with pytest.raises(ValueError, match="non supportée"):
        await client.request("TRACE", "/api/v1/about")


# ---------------------------------------------------------------------------
# catalog.py — edge cases
# ---------------------------------------------------------------------------


def test_catalog_case_insensitive_limits_and_missing_file(monkeypatch: pytest.MonkeyPatch) -> None:
    # Recherche insensible à la casse
    spec = catalog.get_endpoint_spec("get__ideas")
    assert spec is not None
    assert catalog.get_endpoint_spec("does_not_exist") is None

    # Limites bornées
    assert len(catalog.search_endpoints(query="", limit=0)) == 1
    assert len(catalog.search_endpoints(query="", limit=500)) <= 100

    # Fichier inexistant -> repli propre
    monkeypatch.setenv("IDHALL_REFERENCE_JSON", "/nonexistent/path/idhall_ref.json")
    catalog._load_reference.cache_clear()
    try:
        assert catalog.search_endpoints("ideas") == []
        assert catalog.get_endpoint_spec("GET__ideas") is None
    finally:
        monkeypatch.delenv("IDHALL_REFERENCE_JSON", raising=False)
        catalog._load_reference.cache_clear()
