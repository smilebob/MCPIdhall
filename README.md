# MCPIdhall — FastMCP Server for the IDhall REST API

> 🇬🇧 **English** | [🇫🇷 **Version française (README.fr.md)**](README.fr.md)

![MCPIdhall — FastMCP Server for IDhall REST API v1](docs/assets/social-preview.png)

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![FastMCP](https://img.shields.io/badge/MCP-FastMCP_4-6E56CF)](src/mcp_idhall/server.py)
[![OpenAPI](https://img.shields.io/badge/OpenAPI-3.1.0_(208_endpoints)-6BA539?logo=openapiinitiative&logoColor=white)](docs/openapi.json)
[![Docker](https://img.shields.io/badge/Docker-amd64_%7C_arm64-2496ED?logo=docker&logoColor=white)](Dockerfile)
[![Build & Publish Docker](https://github.com/smilebob/MCPIdhall/actions/workflows/docker-publish.yml/badge.svg)](https://github.com/smilebob/MCPIdhall/actions/workflows/docker-publish.yml)
[![Glama MCP Server](https://glama.ai/mcp/servers/smilebob/MCPIdhall/badges/score.svg)](https://glama.ai/mcp/servers/smilebob/MCPIdhall)
[![Docs & OpenAPI Explorer](https://img.shields.io/badge/Docs-GitHub_Pages_%2B_OpenAPI-0284C7?logo=githubpages&logoColor=white)](https://smilebob.github.io/MCPIdhall/)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-smilebob-mcpidhall-32488372/badge.svg)](https://www.tensorblock.co/mcp/servers/github-smilebob-mcpidhall-32488372)


**MCPIdhall** is an open-source **Model Context Protocol (MCP)** server built with **FastMCP**, providing full **read/write** access to the **IDhall REST API v1** (*Humanperf Software* — innovation management, continuous improvement, and action plan platform).

> 🌐 **Online Documentation & Interactive OpenAPI 3.1.0 Explorer:** [smilebob.github.io/MCPIdhall](https://smilebob.github.io/MCPIdhall/) · [Version française](https://smilebob.github.io/MCPIdhall/fr/)

---

## Key Features

* **Per-User JWT Authentication (Strict RBAC):** Every user supplies their own IDhall JWT token; no shared credentials are stored on the server. All actions strictly respect each user's IDhall access profile.
* **100% Coverage of All 208 IDhall v1 Endpoints:** 33 curated, strongly-typed tools (initiatives, drafts, workflow transitions, action plans, contributions, memos, tags, opportunity analysis, users, 23 reference catalogs) + a universal `idhall_api_request` escape-hatch tool backed by a zero-latency local endpoint catalog.
* **Dual Transport:** `stdio` (local desktop clients: Antigravity, Claude Desktop, Cursor, VS Code) and `streamable-http` / `sse` (shared multi-user team server).
* **Resilient & Hardened:** Automatic exponential backoff on `HTTP 429` (and idempotent `5xx`), structured RFC 7807 `application/problem+json` error formatting, JSON audit logging (`stderr`, zero secrets), LAN-friendly anti-DNS-rebinding middleware, non-root `read_only` multi-arch (`amd64`/`arm64`) Docker image with SPDX SBOM & SLSA provenance published to **GHCR**.
* **Hardened Agent Skill & Operational Guardrails:** Canonical token-optimized [`idhall` skill](skills/idhall/SKILL.md) with guided initiative creation, automatic action extraction & task deduplication on contributions (`W6`), and targeted spelling confirmation for unverified proper nouns and uncertain/dictated words across all free-text writes.
* **Complete Bilingual Documentation (EN / FR):** Embedded **OpenAPI 3.1.0** specification (`128` paths, `125` schemas), complete 208-endpoint synthesis, step-by-step user guide, Docker / Portainer / Nginx Proxy Manager guide, and 1-page IT / DSI Security Brief.

---

## Quick Start

### 1. Local Mode (`stdio` — Antigravity, Claude Desktop, Cursor, VS Code)

**Fastest option (zero clone, direct from GitHub via `uvx`):**

```json
{
  "mcpServers": {
    "idhall": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],
      "env": {
        "IDHALL_API_TOKEN": "<your_idhall_jwt_token>"
      }
    }
  }
}
```

**From source (clone + `uv sync`):**

```bash
git clone https://github.com/smilebob/MCPIdhall.git
cd MCPIdhall
uv sync
```

Add the server to your MCP client configuration with your personal IDhall JWT token (`My Account > Login & Security > REST API authentication tokens`):

```json
{
  "mcpServers": {
    "idhall": {
      "command": "uv",
      "args": ["--directory", "/path/to/MCPIdhall", "run", "mcp-idhall"],
      "env": {
        "IDHALL_API_TOKEN": "<your_idhall_jwt_token>"
      }
    }
  }
}
```

### 2. Multi-User Team Server (`Docker` / `Portainer` / `streamable-http`)

```bash
docker run -d \
  --name mcp-idhall \
  --restart unless-stopped \
  -p 127.0.0.1:8000:8000 \
  -e IDHALL_ALLOWED_HOSTS="*.idhall.com" \
  -e IDHALL_LANGUAGE="en" \
  -e IDHALL_TIMEZONE="UTC" \
  ghcr.io/smilebob/mcpidhall:latest
```

Each remote MCP client connects over HTTPS with its own user JWT:

```json
{
  "mcpServers": {
    "idhall": {
      "url": "https://mcp-idhall.your-domain.com/mcp",
      "headers": {
        "Authorization": "Bearer <your_idhall_jwt_token>"
      }
    }
  }
}
```

*(Your IDhall instance URL is automatically inferred from the JWT `iss` claim, or can be overridden via `IDHALL_BASE_URL` / `X-IDhall-Base-Url`.)*

---

## Exposed MCP Tools (34 Tools — 100% of 208 Endpoints)

| Category | Tools |
| :--- | :--- |
| **Identity & Discovery (4)** | `idhall_about`, `idhall_whoami`, `idhall_search_endpoints`, `idhall_get_endpoint_spec` |
| **Initiatives CRUD & Drafts (9)** | `idhall_list_ideas`, `idhall_count_ideas`, `idhall_get_idea`, `idhall_get_idea_input_availability`, `idhall_create_idea`, `idhall_create_idea_draft`, `idhall_publish_idea_draft`, `idhall_update_idea`, `idhall_delete_idea` |
| **Workflow & Stages (2)** | `idhall_get_idea_stage`, `idhall_transition_idea_stage` *(10 transitions + cancel)* |
| **Implementation & Action Plans (7)** | `idhall_get_idea_implementation`, `idhall_update_idea_implementation_progress`, `idhall_list_action_plan_tasks`, `idhall_create_action_plan_task`, `idhall_update_action_plan_task`, `idhall_update_task_progress`, `idhall_delete_action_plan_task` |
| **Collaboration & Opportunity (7)** | `idhall_list_idea_contributions`, `idhall_add_idea_contribution`, `idhall_get_idea_memo`, `idhall_set_idea_memo`, `idhall_get_idea_tags`, `idhall_manage_idea_tags`, `idhall_get_opportunity_analysis` |
| **Users & Reference Data (3)** | `idhall_list_users`, `idhall_get_user`, `idhall_list_reference_items` *(23 catalogs: plans, sites, organizations, categories, risks, stakeholders…)* |
| **Binary Attachments (1)** | `idhall_upload_resource` *(`multipart/form-data` uploads on ideas, opportunity analyses, tasks, plans, events, risks)* |
| **Universal Escape Hatch (1)** | `idhall_api_request` *(full `GET`/`POST`/`PUT`/`PATCH`/`DELETE` access to all 208 endpoints)* |

---

## Documentation & Resources

| Document | 🇬🇧 English | 🇫🇷 Français |
| :--- | :--- | :--- |
| **Project Overview** | [`README.md`](README.md) | [`README.fr.md`](README.fr.md) |
| **User Guide (Beginner to Pro)** | [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) | [`docs/GUIDE_UTILISATEUR.md`](docs/GUIDE_UTILISATEUR.md) |
| **Docker, Portainer & NPM Guide** | [`docs/DOCKER_PORTAINER_GUIDE.md`](docs/DOCKER_PORTAINER_GUIDE.md) | [`docs/GUIDE_DOCKER_PORTAINER.md`](docs/GUIDE_DOCKER_PORTAINER.md) |
| **IT / DSI Architecture & Security Brief** | [`docs/IT_SECURITY_BRIEF.md`](docs/IT_SECURITY_BRIEF.md) | [`docs/DSI_SECURITY_BRIEF.md`](docs/DSI_SECURITY_BRIEF.md) |
| **Agent Skill (Antigravity)** | [`skills/idhall/SKILL.md`](skills/idhall/SKILL.md) | [`skills/idhall/SKILL.md`](skills/idhall/SKILL.md) |
| **One-Prompt Setup (Antigravity)** | [`docs/ANTIGRAVITY_SETUP_PROMPT.md`](docs/ANTIGRAVITY_SETUP_PROMPT.md) | [`docs/ANTIGRAVITY_SETUP_PROMPT.md`](docs/ANTIGRAVITY_SETUP_PROMPT.md#version-française--installation-en-1-prompt-pour-antigravity-distant-ou-local) |
| **OpenAPI 3.1.0 Spec (208 endpoints)** | [`docs/openapi.json`](docs/openapi.json) | [`docs/openapi.json`](docs/openapi.json) |
| **API Synthesis (208 endpoints)** | [`docs/IDHALL_API_SYNTHESE.md`](docs/IDHALL_API_SYNTHESE.md) | [`docs/IDHALL_API_SYNTHESE.md`](docs/IDHALL_API_SYNTHESE.md) |
| **Changelog, Security & Contributing** | [`CHANGELOG.md`](CHANGELOG.md) · [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) | [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| **Architecture Contracts (EGM)** | [`EGM.md`](EGM.md) · [`docs/egm/`](docs/egm/2026-12-31_DRIFT_REPORT.md) | [`EGM.md`](EGM.md) · [`docs/egm/`](docs/egm/2026-12-31_DRIFT_REPORT.md) |
| **MCP Registry & AI Discovery** | [`server.json`](server.json) · [`llms.txt`](llms.txt) · [`llms-full.txt`](https://smilebob.github.io/MCPIdhall/llms-full.txt) | [`server.json`](server.json) · [`llms.txt`](llms.txt) · [`llms-full.txt`](https://smilebob.github.io/MCPIdhall/llms-full.txt) |
| **Online Docs & OpenAPI Explorer** | [smilebob.github.io/MCPIdhall](https://smilebob.github.io/MCPIdhall/api/) | [smilebob.github.io/MCPIdhall/fr/api](https://smilebob.github.io/MCPIdhall/fr/api/) |

---

## Compatible AI Clients & Ecosystem

| Client / Platform | Transport | Per-User JWT Auth |
| :--- | :--- | :--- |
| **Google Antigravity** | `stdio` or `streamable-http` (`/mcp`) | `IDHALL_API_TOKEN` or `Authorization: Bearer` |
| **Claude Desktop / Claude Code** | `stdio` or `streamable-http` | `IDHALL_API_TOKEN` or `Authorization: Bearer` |
| **Cursor / Windsurf / VS Code Copilot** | `stdio` or `streamable-http` | `IDHALL_API_TOKEN` or `Authorization: Bearer` |
| **Docker / Portainer / Nginx Proxy Manager** | `streamable-http` (`ghcr.io/smilebob/mcpidhall:latest`) | Header per request (0 server secrets) |
| **Postman / Bruno / Swagger UI** | OpenAPI 3.1.0 ([`docs/openapi.json`](docs/openapi.json)) | Bearer JWT |

---

## Frequently Asked Questions (FAQ)

* **How do I connect Claude Desktop, Cursor, or Antigravity to IDhall (Humanperf)?**
  Generate a personal JWT token in IDhall (`My Account > Login & Security > REST API authentication tokens`) and configure `MCPIdhall` in `stdio` or remote `streamable-http` mode. See [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md).
* **Is there an OpenAPI / Swagger specification for the IDhall REST API v1?**
  Yes — [`docs/openapi.json`](docs/openapi.json) provides a validated OpenAPI 3.1.0 schema covering all 208 endpoints (128 paths, 125 typed schemas) extracted from IDhall's introspection API.
* **Can I deploy a read-only IDhall MCP server for my team?**
  Yes — set `IDHALL_READ_ONLY=true` to block all `POST`/`PUT`/`PATCH`/`DELETE` operations at the server boundary (`HTTP 403`).
* **Does MCPIdhall support file attachments?**
  Yes — `idhall_upload_resource` uploads binary files via RFC 7578 `multipart/form-data` on ideas, opportunity analyses, action plan tasks, plans, events, and risks.

### Installing the Agent Skill (Antigravity)

The bundled [`skills/idhall/`](skills/idhall/SKILL.md) skill provides a complete, 100% generic operational playbook for IDhall (full 13-state lifecycle, guided creation with approver & planned dates, opportunity analysis, structured action plans with phases/sections/tasks, effectiveness audits, GRC catalogs, write-safety guardrails, and verified API v1 cheatsheet):

```bash
mkdir -p ~/.gemini/config/skills
cp -r skills/idhall ~/.gemini/config/skills/
```

**One-Prompt Auto-Setup (Remote or Local MCP + Skill — Linux, macOS & Windows):** share [`docs/ANTIGRAVITY_SETUP_PROMPT.md`](docs/ANTIGRAVITY_SETUP_PROMPT.md) with any Antigravity user so Antigravity lets them choose between a remote HTTPS server or a local `stdio` installation, installs `skills/idhall/`, and guides local JWT setup without putting secrets in the prompt.

## Running Tests

```bash
uv sync --extra dev
uv run pytest -v
```

---

## License

Licensed under the **Apache License 2.0** — see [`LICENSE`](LICENSE).
*This is a community open-source project and is not affiliated with Humanperf Software.*
