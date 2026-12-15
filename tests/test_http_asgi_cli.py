"""Tests ASGI réels (/health, Streamable HTTP MCP), middleware sécurité LAN et CLI main()."""

from __future__ import annotations

import base64
import json
import sys
import time
from typing import Any

import httpx
import pytest
import respx
from starlette.middleware import Middleware
from starlette.responses import JSONResponse
from starlette.types import Message, Receive, Scope, Send

from mcp_idhall import __version__, server
from mcp_idhall.auth import set_active_transport


def _make_jwt(sub: int = 77) -> str:
    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256"}).encode()).decode().rstrip("=")
    body = (
        base64.urlsafe_b64encode(
            json.dumps({"iss": "https://example.idhall.com", "sub": sub, "exp": int(time.time()) + 3600}).encode()
        )
        .decode()
        .rstrip("=")
    )
    return f"{header}.{body}.sig"


@respx.mock
async def test_asgi_health_and_streamable_http_mcp_session() -> None:
    """Exécute un cycle complet /health + initialize + tools/list + tools/call via ASGI."""
    set_active_transport("streamable-http")
    respx.get("https://example.idhall.com/api/v1/about").mock(
        return_value=httpx.Response(200, json={"version": "v1", "status": "up"})
    )

    app = server.mcp.http_app(
        transport="streamable-http",
        middleware=[Middleware(server.LANFriendlySecurityMiddleware)],
    )
    transport = httpx.ASGITransport(app=app)
    token = _make_jwt()

    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as client:
            # 1. /health sans authentification
            health = await client.get("/health")
            assert health.status_code == 200
            assert health.json() == {"status": "ok", "service": "mcp-idhall", "version": __version__}

            # 2. MCP initialize
            headers = {
                "Accept": "application/json, text/event-stream",
                "Authorization": f"Bearer {token}",
            }
            init_resp = await client.post(
                "/mcp",
                headers=headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-03-26",
                        "capabilities": {},
                        "clientInfo": {"name": "pytest", "version": "1.0"},
                    },
                },
            )
            assert init_resp.status_code == 200
            session_id = init_resp.headers.get("mcp-session-id")
            if session_id:
                headers["mcp-session-id"] = session_id

            # 3. MCP tools/list -> 34 outils
            list_resp = await client.post(
                "/mcp",
                headers=headers,
                json={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            )
            assert list_resp.status_code == 200
            raw_list = list_resp.text
            data_line = next((line[6:] for line in raw_list.splitlines() if line.startswith("data: ")), raw_list)
            tools = json.loads(data_line)["result"]["tools"]
            assert len(tools) == 34

            # 4. MCP tools/call -> idhall_about avec JWT Bearer
            call_resp = await client.post(
                "/mcp",
                headers=headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {"name": "idhall_about", "arguments": {}},
                },
            )
            assert call_resp.status_code == 200
            assert "v1" in call_resp.text


def test_is_origin_allowed_and_max_body_helpers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MCP_ALLOWED_ORIGINS", raising=False)
    monkeypatch.delenv("MCP_MAX_HTTP_BODY_BYTES", raising=False)

    assert server.is_origin_allowed("http://192.168.1.50:8000", "192.168.1.50:8000") is True
    assert server.is_origin_allowed("https://mcp.example.org", "mcp.example.org") is True
    assert server.is_origin_allowed("https://mcp.example.org.evil.com", "mcp.example.org") is False
    assert server.is_origin_allowed("javascript:alert(1)", "localhost:8000") is False
    assert server.is_origin_allowed("file:///etc/passwd", "localhost:8000") is False

    monkeypatch.setenv("MCP_ALLOWED_ORIGINS", "https://trusted.local, https://admin.local/")
    assert server.is_origin_allowed("https://trusted.local", "192.168.1.50:8000") is True
    assert server.is_origin_allowed("https://admin.local", "192.168.1.50:8000") is True
    assert server.is_origin_allowed("https://other.local", "192.168.1.50:8000") is False

    monkeypatch.setenv("MCP_ALLOWED_ORIGINS", "*")
    assert server.is_origin_allowed("https://anywhere.example", "192.168.1.50:8000") is True

    default_max = server.get_max_http_body_bytes()
    assert default_max > 25 * 1024 * 1024
    monkeypatch.setenv("MCP_MAX_HTTP_BODY_BYTES", "2048")
    assert server.get_max_http_body_bytes() == 2048
    monkeypatch.setenv("MCP_MAX_HTTP_BODY_BYTES", "not-a-number")
    assert server.get_max_http_body_bytes() == default_max


async def test_middleware_streaming_body_limit_and_non_http_passthrough(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MCP_MAX_HTTP_BODY_BYTES", "16")
    passthrough_seen: list[str] = []

    async def inner_app(scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            passthrough_seen.append(scope["type"])
            return
        # Consomme le corps en streaming
        while True:
            msg = await receive()
            if not msg.get("more_body", False):
                break
        resp = JSONResponse({"ok": True})
        await resp(scope, receive, send)

    mw = server.LANFriendlySecurityMiddleware(inner_app)

    # 1. Non-HTTP scope (lifespan) -> passthrough
    async def noop_receive() -> Message:
        return {"type": "lifespan.startup"}

    async def noop_send(_msg: Message) -> None:
        return None

    await mw({"type": "lifespan"}, noop_receive, noop_send)
    assert passthrough_seen == ["lifespan"]

    # 2. Streaming HTTP body sans Content-Length dépassant 16 octets -> 413
    chunks = [
        {"type": "http.request", "body": b"0123456789", "more_body": True},
        {"type": "http.request", "body": b"0123456789", "more_body": False},
    ]
    idx = 0

    async def streaming_receive() -> Message:
        nonlocal idx
        msg = chunks[idx]
        idx += 1
        return msg

    sent: list[Message] = []

    async def capture_send(msg: Message) -> None:
        sent.append(msg)

    scope: Scope = {
        "type": "http",
        "method": "POST",
        "path": "/mcp",
        "headers": [(b"host", b"127.0.0.1:8000")],
    }
    await mw(scope, streaming_receive, capture_send)
    start_msg = next(m for m in sent if m["type"] == "http.response.start")
    assert start_msg["status"] == 413


def test_cli_main_stdio_and_http_modes(monkeypatch: pytest.MonkeyPatch) -> None:
    run_calls: list[dict[str, Any]] = []
    dotenv_calls: list[bool] = []

    monkeypatch.setattr(server.mcp, "run", lambda **kwargs: run_calls.append(kwargs))
    monkeypatch.setattr(server, "load_dotenv", lambda: dotenv_calls.append(True))

    # Mode stdio (charge .env automatiquement)
    monkeypatch.setattr(sys, "argv", ["mcp-idhall", "--transport", "stdio"])
    server.main()
    assert run_calls[-1] == {"transport": "stdio"}
    assert len(dotenv_calls) == 1

    # Mode streamable-http sans --load-dotenv
    monkeypatch.setattr(
        sys, "argv", ["mcp-idhall", "--transport", "streamable-http", "--host", "127.0.0.1", "--port", "9001"]
    )
    server.main()
    assert run_calls[-1]["transport"] == "streamable-http"
    assert run_calls[-1]["host"] == "127.0.0.1"
    assert run_calls[-1]["port"] == 9001
    assert len(run_calls[-1]["middleware"]) == 1
    assert len(dotenv_calls) == 1

    # Mode sse avec --load-dotenv
    monkeypatch.setattr(sys, "argv", ["mcp-idhall", "--transport", "sse", "--load-dotenv"])
    server.main()
    assert run_calls[-1]["transport"] == "sse"
    assert len(dotenv_calls) == 2
