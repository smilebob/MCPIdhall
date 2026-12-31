"""Tests des invariants sécurité Dockerfile/docker-compose.yml et des scripts générateurs."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_dockerfile_python_parity_and_hardening_invariants() -> None:
    """Vérifie la parité Python builder/runtime, le patching OS, le nettoyage pip et l'étiquette MCP."""
    dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")

    builder_match = re.search(r"FROM\s+ghcr\.io/astral-sh/uv:python(\d+\.\d+)-bookworm-slim", dockerfile)
    runtime_match = re.search(r"FROM\s+python:(\d+\.\d+)-slim-bookworm", dockerfile)
    assert builder_match is not None and runtime_match is not None
    assert builder_match.group(1) == runtime_match.group(1), (
        f"Désynchronisation Python builder ({builder_match.group(1)}) != runtime ({runtime_match.group(1)})"
    )

    assert "apt-get upgrade -y" in dockerfile
    assert "/usr/local/lib/python*/site-packages/pip*" in dockerfile
    assert "/usr/local/lib/python*/site-packages/setuptools*" in dockerfile
    assert "/usr/local/lib/python*/site-packages/wheel*" in dockerfile
    assert "USER mcpuser" in dockerfile
    assert "HEALTHCHECK" in dockerfile and "/health" in dockerfile
    assert 'io.modelcontextprotocol.server.name="io.github.smilebob/mcp-idhall"' in dockerfile


def test_docker_compose_hardening_invariants() -> None:
    compose = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    assert "ghcr.io/smilebob/mcpidhall:latest" in compose
    assert "read_only: true" in compose
    assert "no-new-privileges:true" in compose
    assert "cap_drop:" in compose and "- ALL" in compose
    assert "pids_limit:" in compose
    assert "mem_limit:" in compose
    for env_var in (
        "IDHALL_ALLOW_PRIVATE_NETWORKS",
        "MCP_AUDIT_LOG",
        "MCP_ALLOWED_ORIGINS",
        "MCP_MAX_HTTP_BODY_BYTES",
        "IDHALL_MAX_UPLOAD_BYTES",
        "IDHALL_MAX_RESPONSE_BYTES",
        "IDHALL_ALLOW_CUSTOM_PORTS",
        "IDHALL_ALLOW_BASE_URL_OVERRIDE",
    ):
        assert re.search(rf"^\s+{env_var}:\s*", compose, re.MULTILINE) is not None, (
            f"Variable de durcissement manquante ou commentée dans docker-compose.yml : {env_var}"
        )


def test_build_docs_and_openapi_script_helpers() -> None:
    """Importe scripts/build_docs_and_openapi.py et valide ses fonctions clés de classification/normalisation."""
    script_path = REPO_ROOT / "scripts" / "build_docs_and_openapi.py"
    spec = importlib.util.spec_from_file_location("build_docs_and_openapi", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert mod.classify_tag("/api/v1/ideas") == "Initiatives"
    assert mod.classify_tag("/api/v1/ideas/{id}/action-plan/tasks") == "Initiatives — Plan d'action"
    assert mod.classify_tag("/api/v1/ideas/{id}/stages/current") == "Initiatives — Traitement (Workflow)"
    assert mod.classify_tag("/api/v1/plans") == "Axes"
    assert mod.classify_tag("/api/v1/unknown-domain") == "unknown-domain"

    assert mod.strip_base("https://example.idhall.com/api/v1/ideas", "https://example.idhall.com") == "/api/v1/ideas"
    assert mod.strip_base("https://other.idhall.com/api/v1/plans", "https://example.idhall.com") == "/api/v1/plans"
    assert mod.strip_base("/api/v1/about", "https://example.idhall.com") == "/api/v1/about"


def test_fetch_idhall_reference_anonymize_and_save(tmp_path: Path) -> None:
    """Vérifie l'anonymisation stricte de l'URL et du nom d'hôte tenant lors de la sauvegarde."""
    script_path = REPO_ROOT / "scripts" / "fetch_idhall_reference.py"
    spec = importlib.util.spec_from_file_location("fetch_idhall_reference", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    raw_text = "url=https://tenant-a.idhall.com/api/v1/ideas host=tenant-a.idhall.com"
    cleaned = mod.anonymize_text(raw_text, "https://tenant-a.idhall.com/")
    assert "tenant-a.idhall.com" not in cleaned
    assert cleaned == "url=https://example.idhall.com/api/v1/ideas host=example.idhall.com"

    out_file = tmp_path / "ref.json"
    mod.save_json(
        out_file,
        {
            "base_url": "https://tenant-a.idhall.com",
            "about": {"api": {"endpoints_reference": "https://tenant-a.idhall.com/api/v1/reference/endpoints"}},
            "note": "Hosted on tenant-a.idhall.com",
        },
        base_url="https://tenant-a.idhall.com/",
    )
    saved = out_file.read_text(encoding="utf-8")
    assert "tenant-a.idhall.com" not in saved
    assert "https://example.idhall.com/api/v1/reference/endpoints" in saved
    assert "Hosted on example.idhall.com" in saved
    assert not out_file.with_suffix(".tmp").exists()
