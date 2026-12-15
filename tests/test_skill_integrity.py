"""Tests d'intégrité, de budget tokens, de cohérence API et d'anonymisation de la skill `idhall`."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import get_args

from mcp_idhall.server import REFERENCE_RESOURCES, STAGE_TRANSITIONS

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "idhall"
SKILL_MD = SKILL_DIR / "SKILL.md"
CHEATSHEET_MD = SKILL_DIR / "references" / "api_cheatsheet.md"
API_REF_JSON = REPO_ROOT / "docs" / "idhall_api_reference.json"

_MD_LINK_RE = re.compile(r"\[[^\]]+\]\((\./[^)#]+)\)")
_JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")
_TENANT_URL_RE = re.compile(r"https?://([a-zA-Z0-9-]+)\.idhall\.com")


def test_skill_frontmatter_and_token_budget() -> None:
    content = SKILL_MD.read_text(encoding="utf-8")
    assert content.startswith("---\n"), "SKILL.md doit commencer par un frontmatter YAML."
    end_idx = content.find("\n---\n", 4)
    assert end_idx != -1, "Frontmatter YAML de SKILL.md non fermé."
    fm = content[4:end_idx]
    assert re.search(r"^name:\s*idhall\s*$", fm, re.MULTILINE), "Frontmatter `name: idhall` manquant."
    assert re.search(r"^description:\s*", fm, re.MULTILINE), "Frontmatter `description` manquant."

    size_bytes = len(content.encode("utf-8"))
    assert size_bytes <= 6000, (
        f"SKILL.md dépasse le budget tokens ({size_bytes} octets > 6000 octets). "
        "Déplacez les détails dans `references/`."
    )
    assert "spelling confirmation" in content.lower(), (
        "SKILL.md doit inclure le garde-fou de confirmation orthographique."
    )


def test_skill_markdown_links_resolve() -> None:
    md_files = [SKILL_MD, *sorted((SKILL_DIR / "references").glob("*.md"))]
    assert len(md_files) >= 5, "La skill doit inclure SKILL.md et ses 4 fichiers de référence."
    for md_file in md_files:
        text = md_file.read_text(encoding="utf-8")
        for rel_target in _MD_LINK_RE.findall(text):
            resolved = (md_file.parent / rel_target).resolve()
            assert resolved.is_file(), f"Lien cassé dans {md_file.name} -> {rel_target}"


def test_cheatsheet_matches_live_api_spec_and_server() -> None:
    cheatsheet = CHEATSHEET_MD.read_text(encoding="utf-8")

    # 1. Tous les 23 catalogues de référence du serveur MCP
    for resource in get_args(REFERENCE_RESOURCES):
        assert f"`{resource}`" in cheatsheet, f"Catalogue manquant dans api_cheatsheet.md : {resource}"

    # 2. Toutes les 11 transitions de workflow du serveur MCP
    for action in get_args(STAGE_TRANSITIONS):
        assert f"`{action}`" in cheatsheet, f"Transition manquante dans api_cheatsheet.md : {action}"

    # 3. Tous les 13 statuts IdeaStage.status officiels de la spec API v1
    api_ref = json.loads(API_REF_JSON.read_text(encoding="utf-8"))
    idea_ep = api_ref["endpoint_details"]["GET__ideas__(id)"]
    statuses: list[str] = []
    for cls in idea_ep.get("classes", []):
        if cls.get("name") == "IdeaStage":
            for prop in cls.get("properties", []):
                if prop.get("name") == "status":
                    statuses = [e["value"] for e in prop["type"]["enum"]]
    assert len(statuses) == 13, f"Nombre inattendu de statuts IdeaStage : {len(statuses)}"
    for st in statuses:
        assert f"`{st}`" in cheatsheet, f"Statut IdeaStage manquant dans api_cheatsheet.md : {st}"


def test_skill_files_contain_no_secrets_or_tenant_urls() -> None:
    for md_file in [SKILL_MD, *sorted((SKILL_DIR / "references").glob("*.md"))]:
        text = md_file.read_text(encoding="utf-8")
        assert not _JWT_RE.search(text), f"Jeton JWT détecté dans {md_file}"
        for subdomain in _TENANT_URL_RE.findall(text):
            assert subdomain == "example", (
                f"URL de tenant réel détectée dans {md_file.name}: {subdomain}.idhall.com"
            )
