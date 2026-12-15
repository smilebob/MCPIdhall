"""Tests property-based (Hypothesis) sur les parseurs de sécurité et stress-test concurrence."""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import time
from typing import Any

import httpx
import respx
from hypothesis import given, settings
from hypothesis import strategies as st

from mcp_idhall.auth import IDhallCredentials, _is_non_public_ip
from mcp_idhall.client import IDhallClient, normalize_api_path, sanitize_upload_filename
from mcp_idhall.server import is_origin_allowed


def _make_jwt(payload: dict[str, Any]) -> str:
    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256"}).encode()).decode().rstrip("=")
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    return f"{header}.{body}.sig"


# ---------------------------------------------------------------------------
# Property-based fuzzing (Hypothesis)
# ---------------------------------------------------------------------------


@settings(max_examples=120, deadline=None)
@given(raw=st.text(max_size=120))
def test_fuzz_normalize_api_path_invariants(raw: str) -> None:
    """Aucune entrée arbitraire ne doit produire un chemin sortant de /api/v1/ ou contenant CR/LF/traversal."""
    try:
        normalized = normalize_api_path(raw)
    except ValueError:
        return
    assert normalized.startswith("/api/v1/")
    assert ".." not in normalized.split("/")
    assert "\\" not in normalized
    assert "?" not in normalized and "#" not in normalized
    assert "\r" not in normalized and "\n" not in normalized


@settings(max_examples=120, deadline=None)
@given(raw=st.text(max_size=300))
def test_fuzz_sanitize_upload_filename_invariants(raw: str) -> None:
    """Tout nom de fichier retourné doit être sûr (<= 255 car., sans séparateur, null byte, CR/LF ni traversal)."""
    try:
        safe = sanitize_upload_filename(raw)
    except ValueError:
        return
    assert 1 <= len(safe) <= 255
    assert "/" not in safe and "\\" not in safe
    assert "\x00" not in safe and "\r" not in safe and "\n" not in safe
    assert safe not in {".", ".."}


@settings(max_examples=100, deadline=None)
@given(
    ip=st.one_of(
        st.tuples(st.just(10), st.integers(0, 255), st.integers(0, 255), st.integers(0, 255)),
        st.tuples(st.just(172), st.integers(16, 31), st.integers(0, 255), st.integers(0, 255)),
        st.tuples(st.just(192), st.just(168), st.integers(0, 255), st.integers(0, 255)),
        st.tuples(st.just(100), st.integers(64, 127), st.integers(0, 255), st.integers(0, 255)),
        st.tuples(st.just(127), st.integers(0, 255), st.integers(0, 255), st.integers(0, 255)),
        st.tuples(st.just(169), st.just(254), st.integers(0, 255), st.integers(0, 255)),
    )
)
def test_fuzz_private_and_cgnat_ipv4_always_blocked(ip: tuple[int, int, int, int]) -> None:
    ip_str = ".".join(str(octet) for octet in ip)
    assert _is_non_public_ip(ip_str) is True


@settings(max_examples=80, deadline=None)
@given(
    host=st.from_regex(r"[a-z]{3,10}\.[a-z]{2,5}", fullmatch=True),
    evil=st.from_regex(r"[a-z]{3,8}\.[a-z]{2,4}", fullmatch=True),
)
def test_fuzz_origin_blocks_lookalike_domains(host: str, evil: str) -> None:
    if evil == host:
        return
    assert is_origin_allowed(f"https://{host}.{evil}", host) is False
    assert is_origin_allowed(f"https://{host}@{evil}", host) is False


# ---------------------------------------------------------------------------
# Stress-test de concurrence : 20 utilisateurs simultanés
# ---------------------------------------------------------------------------


@respx.mock
async def test_stress_20_concurrent_users_zero_cross_leak() -> None:
    """20 utilisateurs simultanés avec JWT distincts : 0 fuite croisée et 20 logs d'audit propres."""
    num_users = 20
    tokens = {
        uid: _make_jwt({"iss": "https://example.idhall.com", "sub": uid, "exp": int(time.time()) + 3600})
        for uid in range(1, num_users + 1)
    }
    token_to_uid = {f"Bearer {tok}": uid for uid, tok in tokens.items()}

    def _echo_user(request: httpx.Request) -> httpx.Response:
        uid = token_to_uid[request.headers["authorization"]]
        return httpx.Response(200, json={"id": uid})

    respx.get("https://example.idhall.com/api/v1/users/me").mock(side_effect=_echo_user)

    captured: list[str] = []

    class _ListHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            captured.append(record.getMessage())

    audit_logger = logging.getLogger("mcp_idhall.audit")
    handler = _ListHandler()
    audit_logger.addHandler(handler)
    try:
        clients = [
            IDhallClient(
                IDhallCredentials(token=tok, base_url="https://example.idhall.com", claims={"sub": uid})
            )
            for uid, tok in tokens.items()
        ]
        results = await asyncio.gather(*(c.request("GET", "/api/v1/users/me") for c in clients))
    finally:
        audit_logger.removeHandler(handler)

    assert [r["id"] for r in results] == list(range(1, num_users + 1))
    assert len(captured) == num_users
    parsed = [json.loads(line) for line in captured]
    assert {entry["user_sub"] for entry in parsed} == set(range(1, num_users + 1))
    joined = "\n".join(captured)
    for tok in tokens.values():
        assert tok not in joined
