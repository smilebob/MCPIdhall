"""Tests de contrat dépôt : cohérence de version, OpenAPI 3.1.0, parité FR/EN et hygiène anti-fuite."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any

from mcp_idhall import __version__

REPO_ROOT = Path(__file__).resolve().parent.parent
OPENAPI_PATH = REPO_ROOT / "docs" / "openapi.json"
API_REF_PATH = REPO_ROOT / "docs" / "idhall_api_reference.json"

_JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")
_TENANT_URL_RE = re.compile(r"https?://([a-zA-Z0-9-]+)\.idhall\.com")
_HOME_PATH_RE = re.compile(r"(?:/home/[a-zA-Z0-9._-]+|C:\\Users\\[a-zA-Z0-9._-]+)")
_ALLOWED_TENANT_PLACEHOLDERS = {
    "example",
    "mon-entreprise",
    "my-company",
    "your-company",
    "votre-entreprise",
    "demo",
    "tenant-a",
    "tenant-b",
    "acme",
}


def test_version_consistency_across_project_manifests() -> None:
    """pyproject.toml, __init__.py, server.json (version + tag Docker) et CHANGELOG.md doivent coïncider."""
    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    py_ver = pyproject["project"]["version"]
    assert py_ver == __version__

    server_json = json.loads((REPO_ROOT / "server.json").read_text(encoding="utf-8"))
    assert server_json["version"] == __version__
    oci_id = server_json["packages"][0]["identifier"]
    assert oci_id.endswith(f":{__version__}"), f"Tag Docker incohérent dans server.json : {oci_id}"
    pypi_pkg = server_json["packages"][1]
    assert pypi_pkg["registryType"] == "pypi"
    assert pypi_pkg["identifier"] == "mcp-idhall"
    assert pypi_pkg["version"] == __version__

    changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.MULTILINE)
    assert m is not None and m.group(1) == __version__, (
        f"Dernière version dans CHANGELOG.md ({m.group(1) if m else None}) != {__version__}"
    )


def _iter_refs(node: Any) -> list[str]:
    refs: list[str] = []
    if isinstance(node, dict):
        if "$ref" in node and isinstance(node["$ref"], str):
            refs.append(node["$ref"])
        for v in node.values():
            refs.extend(_iter_refs(v))
    elif isinstance(node, list):
        for item in node:
            refs.extend(_iter_refs(item))
    return refs


def test_openapi_spec_integrity_and_reference_parity() -> None:
    """Valide OpenAPI 3.1.0 : 208 opérations, 0 $ref cassé, anonymisation et parité avec idhall_api_reference.json."""
    openapi = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    assert openapi["openapi"] == "3.1.0"
    assert openapi["servers"][0]["url"] == "https://example.idhall.com"

    http_methods = {"get", "post", "put", "patch", "delete", "head", "options"}
    op_count = sum(
        1 for methods in openapi["paths"].values() for m in methods if m.lower() in http_methods
    )
    assert op_count == 208, f"Nombre d'opérations OpenAPI inattendu : {op_count}"

    schemas = openapi.get("components", {}).get("schemas", {})
    for ref in _iter_refs(openapi):
        assert ref.startswith("#/components/schemas/"), f"$ref inattendu : {ref}"
        schema_name = ref.removeprefix("#/components/schemas/")
        assert schema_name in schemas, f"$ref cassé dans openapi.json : {ref}"

    api_ref = json.loads(API_REF_PATH.read_text(encoding="utf-8"))
    assert len(api_ref.get("endpoints_index", [])) == 208


def test_bilingual_documentation_parity() -> None:
    """Vérifie la présence de toutes les paires de documentation FR/EN et du prompt Antigravity bilingue."""
    required_files = [
        "README.md",
        "README.fr.md",
        "docs/USER_GUIDE.md",
        "docs/GUIDE_UTILISATEUR.md",
        "docs/DOCKER_PORTAINER_GUIDE.md",
        "docs/GUIDE_DOCKER_PORTAINER.md",
        "docs/IT_SECURITY_BRIEF.md",
        "docs/DSI_SECURITY_BRIEF.md",
        "docs/ANTIGRAVITY_SETUP_PROMPT.md",
        "SECURITY.md",
        "CHANGELOG.md",
    ]
    for rel in required_files:
        path = REPO_ROOT / rel
        assert path.is_file() and path.stat().st_size > 200, f"Document manquant ou vide : {rel}"

    prompt_doc = (REPO_ROOT / "docs" / "ANTIGRAVITY_SETUP_PROMPT.md").read_text(encoding="utf-8")
    assert "## English Prompt" in prompt_doc
    assert "Version française" in prompt_doc
    assert "streamable-http" in prompt_doc
    assert "stdio" in prompt_doc


def test_zero_tenant_or_secret_leakage_across_tracked_files() -> None:
    """Garde-fou open-source : 0 JWT, 0 chemin personnel /home/<user> et 0 tenant réel dans les fichiers publics."""
    scan_paths: list[Path] = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "README.fr.md",
        REPO_ROOT / "SECURITY.md",
        REPO_ROOT / "CHANGELOG.md",
        REPO_ROOT / "CONTRIBUTING.md",
        REPO_ROOT / "server.json",
        REPO_ROOT / "llms.txt",
        REPO_ROOT / "EGM.md",
        REPO_ROOT / "src" / "EGM.md",
        REPO_ROOT / "src" / "mcp_idhall" / "EGM.md",
        REPO_ROOT / "scripts" / "EGM.md",
        *sorted((REPO_ROOT / "src" / "mcp_idhall").glob("*.py")),
        *sorted((REPO_ROOT / "scripts").glob("*.py")),
        *sorted((REPO_ROOT / "scripts" / "seo_site").glob("*.py")),
        *[
            p
            for p in sorted((REPO_ROOT / "docs").rglob("*.md"))
            if p.relative_to(REPO_ROOT).as_posix() != "docs/HANDOVER.md"
        ],
        *sorted((REPO_ROOT / "skills" / "idhall").rglob("*.md")),
    ]
    for path in scan_paths:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        assert not _JWT_RE.search(text), f"JWT détecté dans {path.relative_to(REPO_ROOT)}"
        for match in _HOME_PATH_RE.findall(text):
            assert match in {"/home/<user>", r"C:\Users\<user>"}, (
                f"Chemin personnel détecté dans {path.relative_to(REPO_ROOT)} : {match}"
            )
        for subdomain in _TENANT_URL_RE.findall(text):
            assert subdomain.lower() in _ALLOWED_TENANT_PLACEHOLDERS, (
                f"Sous-domaine tenant suspect dans {path.relative_to(REPO_ROOT)} : {subdomain}.idhall.com"
            )


def test_egm_contracts_exist_and_relative_links_resolve() -> None:
    """Vérifie la présence des 4 contrats EGM.md et la résolution de tous leurs liens Markdown relatifs."""
    egm_files = [
        REPO_ROOT / "EGM.md",
        REPO_ROOT / "src" / "EGM.md",
        REPO_ROOT / "src" / "mcp_idhall" / "EGM.md",
        REPO_ROOT / "scripts" / "EGM.md",
    ]
    rel_link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)\)")
    for egm_path in egm_files:
        assert egm_path.is_file() and egm_path.stat().st_size > 100, f"Contrat EGM manquant ou vide : {egm_path}"
        text = egm_path.read_text(encoding="utf-8")
        for raw_target in rel_link_re.findall(text):
            rel_target = raw_target.strip()
            if not rel_target or rel_target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (egm_path.parent / rel_target).resolve()
            assert resolved.is_file(), f"Lien relatif cassé dans {egm_path.relative_to(REPO_ROOT)} -> {rel_target}"


def test_docs_have_no_stale_health_version_or_wrong_ghcr_slug() -> None:
    """Empêche la réapparition d'exemples /health obsolètes ou du mauvais slug GHCR `mcp-idhall`."""
    user_docs: list[Path] = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "README.fr.md",
        REPO_ROOT / "llms.txt",
        *[
            p
            for p in sorted((REPO_ROOT / "docs").glob("*.md"))
            if p.name != "HANDOVER.md"
        ],
    ]
    health_ver_re = re.compile(r'"service"\s*:\s*"mcp-idhall"\s*,\s*"version"\s*:\s*"(\d+\.\d+\.\d+)"')
    wrong_ghcr_re = re.compile(r"ghcr\.io/[^/\s]+/mcp-idhall\b")
    for doc_path in user_docs:
        if not doc_path.is_file():
            continue
        text = doc_path.read_text(encoding="utf-8")
        rel = doc_path.relative_to(REPO_ROOT)
        for found_ver in health_ver_re.findall(text):
            assert found_ver == __version__, (
                f"Version /health obsolète ({found_ver} != {__version__}) dans {rel}"
            )
        assert not wrong_ghcr_re.search(text), f"Mauvais slug GHCR `mcp-idhall` dans {rel}"
        assert "Packages > mcp-idhall" not in text, f"Mauvais nom de package GHCR dans {rel}"
