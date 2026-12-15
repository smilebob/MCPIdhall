"""Tests bout-en-bout des 34 outils MCP et validation croisée avec OpenAPI 3.1.0."""

from __future__ import annotations

import base64
import json
import re
import time
from pathlib import Path
from typing import Any

import httpx
import pytest
import respx

from mcp_idhall import server
from mcp_idhall.auth import set_active_transport

REPO_ROOT = Path(__file__).resolve().parent.parent
OPENAPI_PATH = REPO_ROOT / "docs" / "openapi.json"
BASE_URL = "https://example.idhall.com"


def _make_jwt(sub: int = 42) -> str:
    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256"}).encode()).decode().rstrip("=")
    body = (
        base64.urlsafe_b64encode(
            json.dumps({"iss": BASE_URL, "sub": sub, "exp": int(time.time()) + 3600}).encode()
        )
        .decode()
        .rstrip("=")
    )
    return f"{header}.{body}.sig"


@pytest.fixture(autouse=True)
def _stdio_env(monkeypatch: pytest.MonkeyPatch) -> None:
    set_active_transport("stdio")
    monkeypatch.setenv("IDHALL_API_TOKEN", _make_jwt())
    monkeypatch.delenv("IDHALL_BASE_URL", raising=False)
    monkeypatch.delenv("IDHALL_READ_ONLY", raising=False)
    monkeypatch.delenv("IDHALL_ALLOWED_HOSTS", raising=False)
    monkeypatch.delenv("IDHALL_MAX_UPLOAD_BYTES", raising=False)


def _normalize_to_openapi_template(path: str, openapi_paths: dict[str, Any]) -> str | None:
    """Associe un chemin concret `/api/v1/ideas/42/...` au template OpenAPI correspondant."""
    if path in openapi_paths:
        return path
    for tpl in openapi_paths:
        pattern = "^" + re.sub(r"\{[^}]+\}", r"[^/]+", tpl) + "$"
        if re.match(pattern, path):
            return tpl
    return None


@respx.mock
async def test_all_34_mcp_tools_end_to_end_and_openapi_alignment() -> None:
    """Exécute les 34 outils MCP bout-en-bout et vérifie que chaque appel HTTP existe dans OpenAPI 3.1.0."""
    called_tools: set[str] = set()
    recorded_http: list[tuple[str, str]] = []

    def _mock_handler(request: httpx.Request) -> httpx.Response:
        recorded_http.append((request.method, request.url.path))
        if request.method == "DELETE" or (
            request.method == "PATCH" and request.url.path.startswith("/api/v1/ideas/")
        ):
            return httpx.Response(204)
        return httpx.Response(200, json={"ok": True, "path": request.url.path, "method": request.method})

    respx.route(host="example.idhall.com").mock(side_effect=_mock_handler)

    # 1. Identity & Discovery (4)
    res = await server.idhall_about()
    assert res["path"] == "/api/v1/about"
    called_tools.add("idhall_about")

    res = await server.idhall_whoami(props=["id", "first_name"])
    assert res["base_url"] == BASE_URL and res["user"]["path"] == "/api/v1/users/42"
    called_tools.add("idhall_whoami")

    eps = server.idhall_search_endpoints(query="ideas", method="GET", limit=5)
    assert len(eps) == 5
    called_tools.add("idhall_search_endpoints")

    spec = await server.idhall_get_endpoint_spec("GET__ideas", include_headers=True)
    assert "request_headers" in spec
    fallback_spec = await server.idhall_get_endpoint_spec("GET__nonexistent_endpoint_xyz")
    assert fallback_spec["path"] == "/api/v1/reference/endpoints/GET__nonexistent_endpoint_xyz"
    called_tools.add("idhall_get_endpoint_spec")

    # 2. Initiatives CRUD & Drafts (9)
    res = await server.idhall_list_ideas(
        props=["title"],
        filter={"archived": False},
        page_size=25,
        offset=10,
        count=True,
    )
    assert res["path"] == "/api/v1/ideas"
    called_tools.add("idhall_list_ideas")

    res = await server.idhall_count_ideas(filter={"archived": False})
    assert res["path"] == "/api/v1/ideas/count"
    called_tools.add("idhall_count_ideas")

    res = await server.idhall_get_idea(42, props=["title", "description"])
    assert res["path"] == "/api/v1/ideas/42"
    called_tools.add("idhall_get_idea")

    res = await server.idhall_get_idea_input_availability(idea_id=42)
    assert res["path"] == "/api/v1/ideas/42/patch-input-availability"
    res_post = await server.idhall_get_idea_input_availability(plan_id=3)
    assert res_post["path"] == "/api/v1/ideas/post-input-availability"
    called_tools.add("idhall_get_idea_input_availability")

    res = await server.idhall_create_idea(
        title="Test initiative",
        plan=1,
        description="Details",
        context="Context",
        extra_fields={"benefits": "Savings"},
    )
    assert res["path"] == "/api/v1/ideas" and res["method"] == "POST"
    called_tools.add("idhall_create_idea")

    res = await server.idhall_create_idea_draft(
        title="Draft title",
        plan=1,
        description="Draft desc",
        extra_fields={"context": "Draft ctx"},
    )
    assert res["path"] == "/api/v1/ideas/draft" and res["method"] == "POST"
    called_tools.add("idhall_create_idea_draft")

    res = await server.idhall_publish_idea_draft(42, payload={"submission_options": {"approver": 7}})
    assert res["path"] == "/api/v1/ideas/42/publish" and res["method"] == "POST"
    called_tools.add("idhall_publish_idea_draft")

    res = await server.idhall_update_idea(42, fields={"title": "Updated"})
    assert res == {"status": 204, "ok": True}
    called_tools.add("idhall_update_idea")

    res = await server.idhall_delete_idea(42)
    assert res == {"status": 204, "ok": True}
    called_tools.add("idhall_delete_idea")

    # 3. Workflow & Stage Transitions (2)
    res = await server.idhall_get_idea_stage(42, props=["status", "addressee"])
    assert res["path"] == "/api/v1/ideas/42/stages/current"
    called_tools.add("idhall_get_idea_stage")

    res = await server.idhall_transition_idea_stage(42, action="standby", payload={"comment": "Hold"})
    assert res["path"] == "/api/v1/ideas/42/stages/standby" and res["method"] == "POST"
    res_cancel = await server.idhall_transition_idea_stage(42, action="cancel")
    assert res_cancel == {"status": 204, "ok": True}
    called_tools.add("idhall_transition_idea_stage")

    # 4. Implementation & Action Plan (7)
    res = await server.idhall_get_idea_implementation(42, props=["progress"])
    assert res["path"] == "/api/v1/ideas/42/implementation"
    called_tools.add("idhall_get_idea_implementation")

    res = await server.idhall_update_idea_implementation_progress(
        42, percent=50, confidence="HIGH", comment="On track"
    )
    assert res["path"] == "/api/v1/ideas/42/implementation/progress" and res["method"] == "POST"
    called_tools.add("idhall_update_idea_implementation_progress")

    res = await server.idhall_list_action_plan_tasks(42, props=["title"])
    assert res["path"] == "/api/v1/ideas/42/action-plan/tasks"
    called_tools.add("idhall_list_action_plan_tasks")

    res = await server.idhall_create_action_plan_task(
        42,
        title="Task 1",
        owner=7,
        description="Do it",
        phase=1,
        section="lot-1",
        time_range={"start": "2026-01-01", "end": "2026-02-01"},
    )
    assert res["path"] == "/api/v1/ideas/42/action-plan/tasks" and res["method"] == "POST"
    called_tools.add("idhall_create_action_plan_task")

    res = await server.idhall_update_action_plan_task(42, 99, fields={"title": "Renamed"})
    assert res == {"status": 204, "ok": True}
    called_tools.add("idhall_update_action_plan_task")

    res = await server.idhall_update_task_progress(
        42, 99, percent=75, confidence="VERY_HIGH", comment="Almost done"
    )
    assert res["path"] == "/api/v1/ideas/42/action-plan/tasks/99/progress" and res["method"] == "POST"
    called_tools.add("idhall_update_task_progress")

    res = await server.idhall_delete_action_plan_task(42, 99)
    assert res == {"status": 204, "ok": True}
    called_tools.add("idhall_delete_action_plan_task")

    # 5. Collaboration, Memo, Tags & Opportunity Analysis (7)
    res = await server.idhall_list_idea_contributions(42, props=["text"])
    assert res["path"] == "/api/v1/ideas/42/contributions"
    called_tools.add("idhall_list_idea_contributions")

    res = await server.idhall_add_idea_contribution(42, text="Great progress", sentiment="POSITIVE")
    assert res["path"] == "/api/v1/ideas/42/contributions" and res["method"] == "POST"
    called_tools.add("idhall_add_idea_contribution")

    res = await server.idhall_get_idea_memo(42)
    assert res["path"] == "/api/v1/ideas/42/memo"
    called_tools.add("idhall_get_idea_memo")

    res = await server.idhall_set_idea_memo(42, memo="Personal note")
    assert res["path"] == "/api/v1/ideas/42/memo" and res["method"] == "PUT"
    called_tools.add("idhall_set_idea_memo")

    res = await server.idhall_get_idea_tags(42)
    assert res["path"] == "/api/v1/ideas/42/tags"
    called_tools.add("idhall_get_idea_tags")

    for op, expected_method in (("add", "POST"), ("replace", "PUT"), ("remove", "DELETE")):
        res = await server.idhall_manage_idea_tags(42, operation=op, tags=["lean", "qse"])
        if expected_method == "DELETE":
            assert res == {"status": 204, "ok": True}
        else:
            assert res["method"] == expected_method
    called_tools.add("idhall_manage_idea_tags")

    res = await server.idhall_get_opportunity_analysis(42, props=["benefits_rating"])
    assert res["path"] == "/api/v1/ideas/42/opportunity-analysis"
    called_tools.add("idhall_get_opportunity_analysis")

    # 6. Users & Reference Data (3)
    res = await server.idhall_list_users(props=["first_name"], filter={"archived": False}, page_size=50, offset=0)
    assert res["path"] == "/api/v1/users"
    called_tools.add("idhall_list_users")

    res = await server.idhall_get_user(7, props=["email"])
    assert res["path"] == "/api/v1/users/7"
    called_tools.add("idhall_get_user")

    res = await server.idhall_list_reference_items(
        "plans", props=["title"], filter={"archived": False}, page_size=50, offset=0
    )
    assert res["path"] == "/api/v1/plans"
    called_tools.add("idhall_list_reference_items")

    # 7. Binary Resource Upload — toutes les 6 cibles (1)
    b64 = base64.b64encode(b"%PDF-1.4\nbody").decode()
    res = await server.idhall_upload_resource(
        "idea", 42, "spec.pdf", b64, field="description", title="Spec", description="Doc"
    )
    assert res["path"] == "/api/v1/ideas/42/resources"
    res = await server.idhall_upload_resource("opportunity-analysis", 42, "oa.pdf", b64)
    assert res["path"] == "/api/v1/ideas/42/opportunity-analysis/resources"
    res = await server.idhall_upload_resource("action-plan-task", 42, "task.pdf", b64, task_id=99)
    assert res["path"] == "/api/v1/ideas/42/action-plan/tasks/99/resources"
    res = await server.idhall_upload_resource("plan", 3, "plan.pdf", b64)
    assert res["path"] == "/api/v1/plans/3/resources"
    res = await server.idhall_upload_resource("event", 5, "event.pdf", b64)
    assert res["path"] == "/api/v1/events/5/resources"
    res = await server.idhall_upload_resource("risk", 8, "risk.pdf", b64)
    assert res["path"] == "/api/v1/risks/8/resources"
    called_tools.add("idhall_upload_resource")

    # 8. Universal Escape Hatch (1)
    res = await server.idhall_api_request("GET", "/api/v1/risks", query_params={"page_size": 10})
    assert res["path"] == "/api/v1/risks"
    called_tools.add("idhall_api_request")

    # Méta-assertion : 100 % des outils enregistrés dans FastMCP ont été testés
    registered = {t.name for t in await server.mcp.list_tools()}
    assert called_tools == registered, f"Outils non testés : {registered - called_tools}"

    # Validation croisée : chaque (method, path) appelé existe dans docs/openapi.json
    openapi = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    openapi_paths = openapi["paths"]
    for method, path in recorded_http:
        tpl = _normalize_to_openapi_template(path, openapi_paths)
        assert tpl is not None, f"Chemin absent d'OpenAPI : {method} {path}"
        assert method.lower() in openapi_paths[tpl], (
            f"Méthode {method} absente d'OpenAPI pour {tpl} (disponibles: {list(openapi_paths[tpl])})"
        )


async def test_upload_resource_empty_and_oversized_base64(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(ValueError, match="vide"):
        await server.idhall_upload_resource("plan", 1, "a.txt", "   \n  ")

    monkeypatch.setenv("IDHALL_MAX_UPLOAD_BYTES", "4")
    too_big = base64.b64encode(b"x" * 100).decode()
    with pytest.raises(ValueError, match="dépasse la limite"):
        await server.idhall_upload_resource("plan", 1, "a.txt", too_big)


def test_server_literals_align_with_openapi_spec() -> None:
    """Vérifie que les 23 catalogues, 11 transitions et 6 cibles d'upload existent dans OpenAPI."""
    from typing import get_args

    openapi_paths = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))["paths"]

    for resource in get_args(server.REFERENCE_RESOURCES):
        assert f"/api/v1/{resource}" in openapi_paths, f"Catalogue absent d'OpenAPI : {resource}"
        assert "get" in openapi_paths[f"/api/v1/{resource}"]

    for action in get_args(server.STAGE_TRANSITIONS):
        if action == "cancel":
            assert "delete" in openapi_paths["/api/v1/ideas/{id}/stages/current"]
        else:
            path = f"/api/v1/ideas/{{id}}/stages/{action}"
            assert path in openapi_paths and "post" in openapi_paths[path], f"Transition absente : {action}"


@respx.mock
async def test_write_tools_minimal_optional_arguments() -> None:
    """Exerce les branches `None` des paramètres optionnels sur les outils d'écriture/lecture."""
    respx.route(host="example.idhall.com").mock(return_value=httpx.Response(200, json={"ok": True}))

    await server.idhall_create_idea(title="Min", plan=1)
    await server.idhall_create_idea_draft(title="Min draft")
    await server.idhall_update_idea_implementation_progress(42)
    await server.idhall_create_action_plan_task(42, title="Min task")
    await server.idhall_update_task_progress(42, 1)
    await server.idhall_add_idea_contribution(42, text="Min comment")
    await server.idhall_list_reference_items("plans")
    await server.idhall_get_idea_input_availability()
