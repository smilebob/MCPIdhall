# MCPIdhall — Serveur MCP (FastMCP) pour l'API REST IDhall

> [🇬🇧 **English version (README.md)**](README.md) | 🇫🇷 **Français**

![MCPIdhall — FastMCP Server for IDhall REST API v1](docs/assets/social-preview.png)

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![FastMCP](https://img.shields.io/badge/MCP-FastMCP_4-6E56CF)](src/mcp_idhall/server.py)
[![OpenAPI](https://img.shields.io/badge/OpenAPI-3.1.0_(208_endpoints)-6BA539?logo=openapiinitiative&logoColor=white)](docs/openapi.json)
[![Docker](https://img.shields.io/badge/Docker-amd64_%7C_arm64-2496ED?logo=docker&logoColor=white)](Dockerfile)
[![Build & Publish Docker](https://github.com/smilebob/MCPIdhall/actions/workflows/docker-publish.yml/badge.svg)](https://github.com/smilebob/MCPIdhall/actions/workflows/docker-publish.yml)
[![Glama MCP Server](https://glama.ai/mcp/servers/smilebob/MCPIdhall/badges/score.svg)](https://glama.ai/mcp/servers/smilebob/MCPIdhall)
[![Docs & OpenAPI Explorer](https://img.shields.io/badge/Docs-GitHub_Pages_%2B_OpenAPI-0284C7?logo=githubpages&logoColor=white)](https://smilebob.github.io/MCPIdhall/fr/)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-smilebob-mcpidhall-32488372/badge.svg)](https://www.tensorblock.co/mcp/servers/github-smilebob-mcpidhall-32488372)


**MCPIdhall** est un serveur **Model Context Protocol (MCP)** open-source basé sur **FastMCP**, offrant un accès **lecture et écriture** complet à l'**API REST v1 d'IDhall** (*Humanperf Software* — plateforme de management de l'innovation, d'amélioration continue et de plans d'action).

> 🌐 **Documentation en ligne & Explorateur OpenAPI 3.1.0 interactif :** [smilebob.github.io/MCPIdhall/fr/](https://smilebob.github.io/MCPIdhall/fr/) · [English version](https://smilebob.github.io/MCPIdhall/)

---

## Points forts

* **Authentification JWT par utilisateur (RBAC strict) :** chaque utilisateur fournit son propre jeton JWT IDhall ; aucun secret partagé côté serveur.
* **100 % des 208 endpoints IDhall v1 couverts :** 33 outils métier typés (initiatives, brouillons, workflow, plans d'action, contributions, mémo, tags, analyse d'opportunité, utilisateurs, 23 référentiels) + un outil universel `idhall_api_request` couplé à un catalogue local instantané (0 requête réseau).
* **Double transport :** `stdio` (local : Antigravity, Claude Desktop, Cursor, VS Code) et `streamable-http` / `sse` (serveur d'équipe multi-utilisateurs).
* **Résilient et sécurisé :** backoff exponentiel automatique sur `HTTP 429` (et `5xx` idempotents), erreurs RFC 7807 formatées, journalisation d'audit JSON (`stderr`, zéro secret), middleware anti-DNS-rebinding compatible HTTP LAN, image Docker non-root `read_only` multi-arch (`amd64`/`arm64`) avec SBOM SPDX et attestation SLSA publiée sur **GHCR**.
* **Skill Agent durcie & garde-fous métier :** [skill canonique `idhall`](skills/idhall/SKILL.md) optimisée en tokens avec création guidée, extraction automatique d'actions et déduplication des tâches sur les contributions (`W6`), et confirmation orthographique ciblée des noms propres et mots incertains/dictés avant toute écriture en texte libre.
* **Documentation complète bilingue (FR / EN) :** spécification **OpenAPI 3.1.0** (`128` chemins, `125` schémas), synthèse des 208 endpoints, guide utilisateur pas à pas, guide Docker / Portainer / Nginx Proxy Manager et fiche Architecture & Sécurité DSI (1 page).

---

## Démarrage rapide

### 1. En local (`stdio` — Antigravity, Claude Desktop, Cursor, VS Code)

**Option la plus rapide (sans clonage, directement depuis GitHub via `uvx`) :**

```json
{
  "mcpServers": {
    "idhall": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],
      "env": {
        "IDHALL_API_TOKEN": "<votre_jeton_jwt_idhall>"
      }
    }
  }
}
```

**Depuis les sources (clone + `uv sync`) :**

```bash
git clone https://github.com/smilebob/MCPIdhall.git
cd MCPIdhall
uv sync
```

Ajoutez dans la configuration MCP de votre client IA avec votre propre jeton JWT IDhall (`Mon compte > Connexion et sécurité > Jetons d'authentification pour l'API REST`) :

```json
{
  "mcpServers": {
    "idhall": {
      "command": "uv",
      "args": ["--directory", "/chemin/vers/MCPIdhall", "run", "mcp-idhall"],
      "env": {
        "IDHALL_API_TOKEN": "<votre_jeton_jwt_idhall>"
      }
    }
  }
}
```

### 2. En serveur d'équipe multi-utilisateurs (`Docker` / `Portainer` / `streamable-http`)

```bash
docker run -d \
  --name mcp-idhall \
  --restart unless-stopped \
  -p 127.0.0.1:8000:8000 \
  -e IDHALL_ALLOWED_HOSTS="*.idhall.com" \
  -e IDHALL_LANGUAGE="fr" \
  -e IDHALL_TIMEZONE="Europe/Paris" \
  ghcr.io/smilebob/mcpidhall:latest
```

Chaque client MCP distant se connecte en HTTPS avec son propre jeton :

```json
{
  "mcpServers": {
    "idhall": {
      "url": "https://mcp-idhall.votre-domaine.fr/mcp",
      "headers": {
        "Authorization": "Bearer <votre_jeton_jwt_idhall>"
      }
    }
  }
}
```

*(L'URL de l'instance IDhall est déduite automatiquement du claim `iss` du JWT, ou surchargeable via `IDHALL_BASE_URL` / `X-IDhall-Base-Url`.)*

---

## Outils MCP exposés (34 outils — 100 % des 208 endpoints)

| Catégorie | Outils |
| :--- | :--- |
| **Identité & Introspection (4)** | `idhall_about`, `idhall_whoami`, `idhall_search_endpoints`, `idhall_get_endpoint_spec` |
| **Initiatives CRUD & brouillons (9)** | `idhall_list_ideas`, `idhall_count_ideas`, `idhall_get_idea`, `idhall_get_idea_input_availability`, `idhall_create_idea`, `idhall_create_idea_draft`, `idhall_publish_idea_draft`, `idhall_update_idea`, `idhall_delete_idea` |
| **Workflow / Traitement (2)** | `idhall_get_idea_stage`, `idhall_transition_idea_stage` *(10 transitions + annulation)* |
| **Mise en œuvre & Plan d'action (7)** | `idhall_get_idea_implementation`, `idhall_update_idea_implementation_progress`, `idhall_list_action_plan_tasks`, `idhall_create_action_plan_task`, `idhall_update_action_plan_task`, `idhall_update_task_progress`, `idhall_delete_action_plan_task` |
| **Collaboration & Opportunité (7)** | `idhall_list_idea_contributions`, `idhall_add_idea_contribution`, `idhall_get_idea_memo`, `idhall_set_idea_memo`, `idhall_get_idea_tags`, `idhall_manage_idea_tags`, `idhall_get_opportunity_analysis` |
| **Utilisateurs & Référentiels (3)** | `idhall_list_users`, `idhall_get_user`, `idhall_list_reference_items` *(23 référentiels : axes, sites, services, catégories, risques, parties prenantes…)* |
| **Pièces jointes binaires (1)** | `idhall_upload_resource` *(upload `multipart/form-data` sur initiatives, analyses d'opportunité, tâches, axes, évènements, risques)* |
| **Universel (1)** | `idhall_api_request` *(accès complet aux 208 endpoints en `GET`/`POST`/`PUT`/`PATCH`/`DELETE`)* |

---

## Documentation & Ressources

| Document | 🇫🇷 Français | 🇬🇧 English |
| :--- | :--- | :--- |
| **Présentation du projet** | [`README.fr.md`](README.fr.md) | [`README.md`](README.md) |
| **Guide utilisateur (Débutant à Pro)** | [`docs/GUIDE_UTILISATEUR.md`](docs/GUIDE_UTILISATEUR.md) | [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) |
| **Guide Docker, Portainer & NPM** | [`docs/GUIDE_DOCKER_PORTAINER.md`](docs/GUIDE_DOCKER_PORTAINER.md) | [`docs/DOCKER_PORTAINER_GUIDE.md`](docs/DOCKER_PORTAINER_GUIDE.md) |
| **Fiche Architecture & Sécurité DSI** | [`docs/DSI_SECURITY_BRIEF.md`](docs/DSI_SECURITY_BRIEF.md) | [`docs/IT_SECURITY_BRIEF.md`](docs/IT_SECURITY_BRIEF.md) |
| **Skill Agent (Antigravity)** | [`skills/idhall/SKILL.md`](skills/idhall/SKILL.md) | [`skills/idhall/SKILL.md`](skills/idhall/SKILL.md) |
| **Installation en 1 prompt (Antigravity)** | [`docs/ANTIGRAVITY_SETUP_PROMPT.md`](docs/ANTIGRAVITY_SETUP_PROMPT.md#version-française--installation-en-1-prompt-pour-antigravity-distant-ou-local) | [`docs/ANTIGRAVITY_SETUP_PROMPT.md`](docs/ANTIGRAVITY_SETUP_PROMPT.md) |
| **Spécification OpenAPI 3.1.0** | [`docs/openapi.json`](docs/openapi.json) | [`docs/openapi.json`](docs/openapi.json) |
| **Synthèse API (208 endpoints)** | [`docs/IDHALL_API_SYNTHESE.md`](docs/IDHALL_API_SYNTHESE.md) | [`docs/IDHALL_API_SYNTHESE.md`](docs/IDHALL_API_SYNTHESE.md) |
| **Changelog, Sécurité & Contribution** | [`CHANGELOG.md`](CHANGELOG.md) · [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) | [`CHANGELOG.md`](CHANGELOG.md) · [`SECURITY.md`](SECURITY.md) |
| **Contrats d'architecture (EGM)** | [`EGM.md`](EGM.md) · [`docs/egm/`](docs/egm/2026-12-31_DRIFT_REPORT.md) | [`EGM.md`](EGM.md) · [`docs/egm/`](docs/egm/2026-12-31_DRIFT_REPORT.md) |
| **Registre MCP & Découverte IA** | [`server.json`](server.json) · [`llms.txt`](llms.txt) · [`llms-full.txt`](https://smilebob.github.io/MCPIdhall/llms-full.txt) | [`server.json`](server.json) · [`llms.txt`](llms.txt) · [`llms-full.txt`](https://smilebob.github.io/MCPIdhall/llms-full.txt) |
| **Docs en ligne & Explorateur OpenAPI** | [smilebob.github.io/MCPIdhall/fr/api](https://smilebob.github.io/MCPIdhall/fr/api/) | [smilebob.github.io/MCPIdhall/api](https://smilebob.github.io/MCPIdhall/api/) |

---

## Clients IA & Écosystème compatibles

| Client / Plateforme | Transport | Auth JWT par utilisateur |
| :--- | :--- | :--- |
| **Google Antigravity** | `stdio` ou `streamable-http` (`/mcp`) | `IDHALL_API_TOKEN` ou `Authorization: Bearer` |
| **Claude Desktop / Claude Code** | `stdio` ou `streamable-http` | `IDHALL_API_TOKEN` ou `Authorization: Bearer` |
| **Cursor / Windsurf / VS Code Copilot** | `stdio` ou `streamable-http` | `IDHALL_API_TOKEN` ou `Authorization: Bearer` |
| **Docker / Portainer / Nginx Proxy Manager** | `streamable-http` (`ghcr.io/smilebob/mcpidhall:latest`) | En-tête par requête (0 secret serveur) |
| **Postman / Bruno / Swagger UI** | OpenAPI 3.1.0 ([`docs/openapi.json`](docs/openapi.json)) | Bearer JWT |

---

## Questions fréquentes (FAQ)

* **Comment connecter Claude Desktop, Cursor ou Antigravity à IDhall (Humanperf) ?**
  Générez un jeton JWT personnel dans IDhall (`Mon compte > Connexion et sécurité > Jetons d'authentification pour l'API REST`) et configurez `MCPIdhall` en mode `stdio` ou `streamable-http`. Voir [`docs/GUIDE_UTILISATEUR.md`](docs/GUIDE_UTILISATEUR.md).
* **Existe-t-il une spécification OpenAPI / Swagger pour l'API REST IDhall v1 ?**
  Oui — [`docs/openapi.json`](docs/openapi.json) fournit un schéma OpenAPI 3.1.0 validé couvrant les 208 endpoints (128 chemins, 125 schémas typés).
* **Peut-on déployer un serveur MCP IDhall en lecture seule ?**
  Oui — définissez `IDHALL_READ_ONLY=true` pour bloquer tout `POST`/`PUT`/`PATCH`/`DELETE` côté serveur (`HTTP 403`).
* **MCPIdhall gère-t-il l'envoi de pièces jointes ?**
  Oui — `idhall_upload_resource` téléverse des fichiers binaires en `multipart/form-data` (RFC 7578) sur les initiatives, analyses d'opportunité, tâches de plan d'action, axes, évènements et risques.

### Installer la Skill Agent (Antigravity)

La skill intégrée [`skills/idhall/`](skills/idhall/SKILL.md) fournit un guide opérationnel complet et 100 % générique pour IDhall (cycle de vie complet sur 13 statuts, création guidée avec approbateur et dates prévisionnelles, analyse d'opportunité, plans d'action structurés en phases/lots/tâches, vérifications d'efficacité, référentiels GRC, garde-fous d'écriture et mémento API v1 vérifié) :

```bash
mkdir -p ~/.gemini/config/skills
cp -r skills/idhall ~/.gemini/config/skills/
```

**Installation automatique en 1 prompt (MCP distant ou local + Skill — Linux, macOS & Windows) :** partagez [`docs/ANTIGRAVITY_SETUP_PROMPT.md`](docs/ANTIGRAVITY_SETUP_PROMPT.md#version-française--installation-en-1-prompt-pour-antigravity-distant-ou-local) avec n'importe quel utilisateur d'Antigravity pour qu'Antigravity lui propose le choix entre un serveur distant HTTPS ou une installation locale `stdio`, installe `skills/idhall/` et le guide pour saisir son jeton JWT localement sans jamais exposer de secret dans le prompt.

## Tests

```bash
uv sync --extra dev
uv run pytest -v
```

---

## Licence

Distribué sous licence **Apache 2.0** — voir [`LICENSE`](LICENSE).
*Ce projet communautaire n'est pas affilié à Humanperf Software.*
