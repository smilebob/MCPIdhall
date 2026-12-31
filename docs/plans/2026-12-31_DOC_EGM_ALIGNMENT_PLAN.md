# Plan de développement — Reprise en main, Alignement Documentation FR/EN, Contrats EGM & Hygiène (`v0.4.0`)

> **Date :** 2026-12-31  
> **Base Git :** `main` @ `6a59fca` (clôturé sur `v0.4.1` @ `d6a9b54`)  
> **Statut :** **Terminé & Archivé (2026-12-31)** — Intégralement exécuté (commits `4332e6c`, `7d7db22`, `bc90d96`, `2ea9a98`, `b5a0f11`, `8521a2c`, `d6a9b54`) ; voir la section 8 pour le triage final `v0.4.1`.  
> **Stratégie de version :** Plan initial exécuté sur `0.4.0`, suivi de la release `v0.4.1` (`2ea9a98`).

---

## 1. Contexte & Synthèse du croisement (`EGM.md` × Drift Report × Docs Legacy × Code)

L'état réel du code sur `6a59fca` (`v0.4.0` + suite de tests 9 couches) est sain :
- **34 outils MCP** (`33` dédiés + `idhall_api_request`), **23 catalogues de référence**, **11 transitions**, **6 cibles d'upload**, **19 variables d'environnement runtime** (+ `MCP_BIND_IP` côté Docker Compose).
- **8 fichiers de tests** (`tests/`), fuzzing Hypothesis et seuil de couverture CI `>= 95 %` (`pyproject.toml`).
- **4 contrats EGM** (`EGM.md`, `src/EGM.md`, `src/mcp_idhall/EGM.md`, `scripts/EGM.md`) générés à 100 % de couverture source (3 038 / 3 038 lignes), audités avec **0 dérive `High`** et **0 hallucination**.

Le croisement entre les contrats `EGM.md`, le drift report (`2026-12-31_DRIFT_REPORT.md`) et les documents legacy a mis en évidence 5 familles d'écarts à résorber sans toucher au code métier :
1. **Organisation & suivi Git :** 4 `EGM.md` et `HANDOVER.md` non trackés, drift report hors dépôt, `.coverage` absent de `.gitignore`.
2. **Drift report EGM (`3 Medium`, `5 Low`) :** gelé volontairement pour arbitrage ultérieur et archivé dans `docs/egm/`.
3. **Bugs factuels & dérives dans la doc legacy :** version `/health` figée à `0.1.0`, mauvais slug GHCR `mcp-idhall` (au lieu de `mcpidhall`), comptage `llms.txt` (`34 + 1` au lieu de `33 + 1`), description trompeuse de `IDHALL_API_TOKEN` en HTTP, exemple on-premise incomplet (`IDHALL_ALLOW_PRIVATE_NETWORKS=true` absent), duplication Docker/NPM dans `docs/GUIDE_UTILISATEUR.md`, omission de ~9 variables d'environnement et des ajouts `v0.4.0` dans les guides utilisateur, `scripts` absent de `ruff check` dans `CONTRIBUTING.md`.
4. **Décalage infra / registre MCP :** 7 variables d'environnement absentes du relais `docker-compose.yml`, `IDHALL_MAX_UPLOAD_BYTES` absent de `.env.docker.example`, binding `-p 8000:8000` (toutes interfaces) dans les guides Docker/Portainer au lieu de `127.0.0.1:8000:8000`, et `server.json` limité à 5 variables d'environnement.
5. **Garde-fous automatisés incomplets :** `tests/test_repo_contract.py` et `.agents/rules/mcpidhall-hygiene.md` ne protègent pas encore les `EGM.md`, `docs/egm/*.md`, ni contre les régressions `/health` (`0.1.0`) ou le slug GHCR erroné.

---

## 2. Résultat du triage `/grill-me` (3 étapes)

### 2.1 Écarté — Obsolète ou déjà fait
- **Suite de tests 9 couches, fuzzing Hypothesis, couverture `>= 95 %` & CI `ruff check src tests scripts`** : déjà livrés par le commit `6a59fca` (post-`v0.4.0`) et actifs dans `.github/workflows/docker-publish.yml`. L'ancien bilan `28 passed / 2 fichiers` de `HANDOVER.md` est **écarté (obsolète)**.
- **Bloc Docker / NPM / GHCR dupliqué dans `docs/GUIDE_UTILISATEUR.md:239-280`** (qui portait `"version":"0.1.0"` et `ghcr.io/<votre-user-ou-org>/mcp-idhall`) : **écarté (obsolète)**, remplacé par un renvoi unique vers `docs/GUIDE_DOCKER_PORTAINER.md`.
- **Aucune tâche externe de `HANDOVER.md` n'est encore close** : Portainer, Glama TDQS et la PR `awesome-mcp-servers#22276` restent actifs dans les seaux ci-dessous.

### 2.2 Décisions « Garder tel quel » vs « Corriger »

| Élément | Décision | Justification |
| :--- | :---: | :--- |
| **4 comportements latents code / `Dockerfile`** (`auth.py:156-157` DNS fail-open hors-ligne, `server.py:1544` `int(MCP_PORT)`, `build_docs_and_openapi.py:494` titre `208`, `Dockerfile:37` `OS_PATCH_REV=2026-12-10`) | **Garder tel quel** | Zéro dette critique ; zéro changement de code métier dans cette reprise en main. |
| **5 points `Low` du drift report (`2026-12-31_DRIFT_REPORT.md`)** | **Garder tel quel (`Accept deviation`)** | Acceptés définitivement pour garder des contrats `EGM.md` concis et lisibles. |
| **3 points `Medium` du drift report (`src/mcp_idhall/EGM.md`)** | **Corriger plus tard (Seau C)** | Les 4 `EGM.md` restent intacts dans cette passe ; le drift report est archivé tel quel dans `docs/egm/2026-12-31_DRIFT_REPORT.md`. |
| **Docs legacy FR/EN + `docker-compose.yml` + `.env.docker.example` + `server.json` + tests de contrat + `.gitignore` + règle d'hygiène** | **Corriger (Seau A)** | Résorbe toute incohérence sécurité, déploiement, parité FR/EN et anti-fuite en un seul lot propre. |

### 2.3 Classement des prochaines actions en 3 seaux

#### Seau (A) — Dette bloquante / sécurité (à exécuter en priorité)
1. **[Ops prod — hors Git]** Redéployer le conteneur en production sur **Portainer** (`ghcr.io/smilebob/mcpidhall:0.4.0` ou `:latest`) pour activer le durcissement `v0.4.0` (SSRF CGNAT/443, middleware `Origin`/body-cap, patch Debian `CVE-2026-53613`).
2. **[Structure & anti-fuite]** Mettre à jour `.gitignore` (`.coverage`, `docs/HANDOVER.md`), déplacer et actualiser `HANDOVER.md` → `docs/HANDOVER.md` (local), archiver `docs/egm/2026-12-31_DRIFT_REPORT.md` tel quel et publier les 4 `EGM.md` colocalisés.
3. **[Infra & Registre]** Relayer les 7 variables sécu/limites manquantes dans `docker-compose.yml`, ajouter `IDHALL_MAX_UPLOAD_BYTES` à `.env.docker.example`, basculer `DOCKER_PORTAINER_GUIDE.md` / `GUIDE_DOCKER_PORTAINER.md` en `127.0.0.1:8000:8000` (avec note LAN/Portainer), corriger `"0.1.0"` → `"0.4.0"` et `mcp-idhall` → `mcpidhall`, compléter `server.json`.
4. **[Docs legacy FR/EN]** Aligner complètement `USER_GUIDE.md` ↔ `GUIDE_UTILISATEUR.md` (correction `IDHALL_API_TOKEN` en mode HTTP, `IDHALL_ALLOW_PRIVATE_NETWORKS=true` sur l'exemple on-premise, matrice des 19 variables runtime, ajouts `v0.4.0`, déduplication Docker/NPM) + mettre à jour `README.md`, `README.fr.md`, `llms.txt`, `CONTRIBUTING.md`, `CHANGELOG.md` (`[Unreleased]`, version `0.4.0` conservée).
5. **[Contrats automatisés]** Étendre `tests/test_repo_contract.py`, `tests/test_docker_and_scripts.py` et `.agents/rules/mcpidhall-hygiene.md` (scan anti-fuite `EGM.md` & `docs/egm/*.md`, intégrité des liens EGM, blocage régression `0.1.0` et slug `mcp-idhall`).

#### Seau (B) — Prochaine feature *(aucune feature code prévue — projet mature en `v0.4.0`)*
1. **[Visibilité / Qualité]** Vérifier et relancer un *Sync / Re-inspect* sur l'admin **Glama** pour confirmer le score **TDQS v1.2 Tier A** sur `v0.4.0`.
2. **[Distribution / Communauté]** Suivre la PR externe `punkpeye/awesome-mcp-servers#22276` jusqu'à fusion.

#### Seau (C) — Plus tard *(backlog opportuniste / maintenance future)*
1. **[EGM.md — 3 `Medium` du drift report]** Appliquer les 3 `Design correction` de priorité `Medium` dans `src/mcp_idhall/EGM.md` (enveloppes `204`/non-JSON + `max_retries` total dans `client.py`, précédence base-URL/headers + JWT nu dans `auth.py`, règles exactes `is_origin_allowed` + formule `get_max_http_body_bytes` dans `server.py`).
2. **[Distribution Python]** Évaluer une publication PyPI (`uvx mcp-idhall` sans `git clone`).
3. **[Couverture outils dédiés]** Évaluer l'ajout d'outils MCP dédiés pour les domaines encore couverts via `idhall_api_request` (audits d'efficacité, édition critères d'analyse d'opportunité, lots/sections de plan d'action, contacts parties prenantes) si la demande terrain apparaît.
4. **[Maintenance future & Release]** Rafraîchir `OS_PATCH_REV` (`Dockerfile`) lors d'un prochain patch OS, régénérer OpenAPI/référence lors d'une montée de version IDhall, et préparer un éventuel bump `v0.4.1` / `v0.5.0` (et traiter si besoin `MCP_PORT` / titre `208` dynamique).

---

## 2 bis. Synthèse des règles d'architecture verrouillées (`/grill-me`)

| Axe | Décision retenue |
| :--- | :--- |
| **Périmètre Seau (A)** | Alignement complet documentation + EGM + infra Docker/`server.json` + tests de contrat + redéploiement Portainer, **zéro modification du code métier**. |
| **Arborescence** | Racine conservée pour les fichiers standard GitHub/packaging (`README.md`, `README.fr.md`, `LICENSE`, `CHANGELOG.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `llms.txt`) + **4 `EGM.md` colocalisés** (`./`, `src/`, `src/mcp_idhall/`, `scripts/`). Centralisation dans `docs/` des guides existants, de `docs/egm/2026-12-31_DRIFT_REPORT.md`, de `docs/HANDOVER.md` et de `docs/plans/`. |
| **Suivi Git** | **Trackés en public :** les 4 `EGM.md` + `docs/egm/2026-12-31_DRIFT_REPORT.md` (+ arbitrage final sur ce plan). **Locaux uniquement (`.gitignore`) :** `docs/HANDOVER.md` et `.coverage`. |
| **Contrats `EGM.md`** | **Ne pas modifier les 4 `EGM.md` dans le Seau (A).** Archiver le drift report tel quel dans `docs/egm/2026-12-31_DRIFT_REPORT.md` ; **3 `Medium`** classés en **Seau (C)**, **5 `Low`** acceptés définitivement (`Accept deviation`). |
| **Docs legacy FR/EN** | Alignement complet : corrections factuelles, matrice complète des 19 variables d'env, documentation `v0.4.0` (`idhall_upload_resource`, garde-fou orthographique, `W6`), déduplication du bloc Docker/NPM dans `GUIDE_UTILISATEUR.md` (renvoi vers `GUIDE_DOCKER_PORTAINER.md`), liens vers `EGM.md` dans `README`, `README.fr.md`, `llms.txt`, `CONTRIBUTING.md`. |
| **Infra & Registre** | Relayer les 7 variables manquantes dans `docker-compose.yml`, ajouter `IDHALL_MAX_UPLOAD_BYTES` à `.env.docker.example`, basculer les guides Docker/Portainer en `127.0.0.1:8000:8000` (avec note LAN/Portainer explicite), compléter `server.json`. |
| **Qualité & Version** | Étendre `tests/test_repo_contract.py` (et `tests/test_docker_and_scripts.py`), mettre à jour `.agents/rules/mcpidhall-hygiene.md`, consigner sous `## [Unreleased]` dans `CHANGELOG.md` en restant sur `0.4.0`. |

---

## 3. Arborescence cible des documents

```text
.
├── EGM.md                                          # [Tracké] Blueprint racine (inchangé dans cette passe)
├── README.md / README.fr.md                        # [Tracké] + lien vers EGM.md
├── CHANGELOG.md                                    # [Tracké] + entrées sous [Unreleased] (version 0.4.0 conservée)
├── SECURITY.md                                     # [Tracké] vérifié conforme
├── CONTRIBUTING.md                                 # [Tracké] ruff scripts + couverture >=95% + EGM.md
├── CODE_OF_CONDUCT.md                              # [Tracké] inchangé
├── LICENSE                                         # [Tracké] inchangé
├── llms.txt                                        # [Tracké] 33+1 outils + liens manquants (sécurité, prompt, EGM)
├── server.json                                     # [Tracké] variables d'env complétées (version 0.4.0 conservée)
├── docker-compose.yml                              # [Tracké] relais des 7 variables d'env manquantes
├── .env.docker.example                             # [Tracké] + IDHALL_MAX_UPLOAD_BYTES
├── .gitignore                                      # [Tracké] + .coverage et docs/HANDOVER.md
├── src/
│   ├── EGM.md                                      # [Tracké] Blueprint intermédiaire (inchangé)
│   └── mcp_idhall/
│       └── EGM.md                                  # [Tracké] Contrat composant (inchangé)
├── scripts/
│   └── EGM.md                                      # [Tracké] Contrat composant (inchangé)
└── docs/
    ├── egm/
    │   └── 2026-12-31_DRIFT_REPORT.md              # [Tracké] Drift report archivé tel quel (0 High, 3 Medium, 5 Low)
    ├── plans/
    │   └── 2026-12-31_DOC_EGM_ALIGNMENT_PLAN.md    # Ce plan de développement
    ├── HANDOVER.md                                 # [Local / .gitignore] Déplacé depuis ./HANDOVER.md et actualisé
    ├── USER_GUIDE.md / GUIDE_UTILISATEUR.md        # [Tracké] Parité FR/EN, 19 env vars, v0.4.0, bloc Docker dédupliqué
    ├── DOCKER_PORTAINER_GUIDE.md / GUIDE_DOCKER_PORTAINER.md  # [Tracké] 0.4.0, mcpidhall, 127.0.0.1 + note LAN
    ├── IT_SECURITY_BRIEF.md / DSI_SECURITY_BRIEF.md           # [Tracké] vérifiés conformes
    ├── ANTIGRAVITY_SETUP_PROMPT.md                 # [Tracké] vérifié conforme à la gate pré-commit
    ├── IDHALL_API_SYNTHESE.md                      # [Tracké] inchangé (généré)
    ├── openapi.json / idhall_api_reference.json    # [Tracké] inchangés (générés)
    └── assets/social-preview.png                   # [Tracké] inchangé
```

---

## 4. Plan d'exécution par phases

### Phase 1 — Structure `docs/`, archivage EGM & `.gitignore`
1. **`.gitignore`**
   - Ajouter `.coverage` et `docs/HANDOVER.md` pour empêcher le suivi accidentel des artefacts locaux de couverture et des notes personnelles d'exploitation.
2. **`docs/egm/2026-12-31_DRIFT_REPORT.md`**
   - Copier le rapport d'audit tel quel depuis la session dans `docs/egm/2026-12-31_DRIFT_REPORT.md`.
   - Vérifier l'absence totale de chemin personnel ou de tenant réel (conformité `test_zero_tenant_or_secret_leakage_across_tracked_files`).
   - Ne modifier aucun des 4 fichiers `EGM.md`.
3. **`HANDOVER.md` → `docs/HANDOVER.md` (local uniquement)**
   - Déplacer `./HANDOVER.md` vers `docs/HANDOVER.md` et mettre à jour la section *État actuel & Tests* pour refléter le commit `6a59fca` (8 fichiers de tests, fuzzing Hypothesis, couverture `>= 95 %`, `uv run ruff check src tests scripts`) ainsi que l'ajout des 4 `EGM.md` et de `docs/egm/2026-12-31_DRIFT_REPORT.md`, tout en conservant le suivi des 3 TODOs d'exploitation (Portainer redeploy, Glama TDQS re-inspect, PR `awesome-mcp-servers`).

---

### Phase 2 — Réconciliation des docs legacy racine (`README`, `llms.txt`, `CONTRIBUTING.md`)
1. **`README.md` et `README.fr.md`**
   - Ajouter une entrée bilingue vers [`EGM.md`](../../EGM.md) (contrats d'architecture / interface / invariants) dans le tableau `Documentation & Resources` / `Documentation & Ressources`.
   - Vérifier qu'aucune divergence FR/EN n'est introduite (comptage 34 outils = 33 dédiés + `idhall_api_request`, badge `0.4.0`/OpenAPI, commandes `uv`).
2. **`llms.txt`**
   - Ligne 11 : corriger `34 curated MCP tools + universal escape hatch` en `33 curated MCP tools + universal escape hatch (34 tools total)` pour cohérence avec `README.md` et `src/mcp_idhall/server.py`.
   - Section `## Key Documentation` : ajouter les liens manquants vers `docs/IT_SECURITY_BRIEF.md`, `docs/DSI_SECURITY_BRIEF.md`, `docs/ANTIGRAVITY_SETUP_PROMPT.md`, `server.json` et `EGM.md`.
3. **`CONTRIBUTING.md`**
   - Ligne 16 : corriger `uv run ruff check src tests` en `uv run ruff check src tests scripts` (aligné avec `.agents/rules/mcpidhall-hygiene.md`).
   - Mentionner le seuil de couverture `>= 95 %` (`pyproject.toml`), la parité bilingue FR/EN contrôlée par `tests/test_repo_contract.py` et la mise à jour des contrats `EGM.md` lors des changements d'interface/invariants.

---

### Phase 3 — Alignement complet `docs/USER_GUIDE.md` ↔ `docs/GUIDE_UTILISATEUR.md`
1. **Déduplication Docker/NPM (Source unique de vérité)**
   - Dans `docs/GUIDE_UTILISATEUR.md` (lignes 239-280), remplacer le bloc Docker / NPM / GHCR dupliqué (qui contenait `"version":"0.1.0"` et `ghcr.io/<votre-user-ou-org>/mcp-idhall:latest`) par un renvoi structuré vers `docs/GUIDE_DOCKER_PORTAINER.md`, en miroir exact de `docs/USER_GUIDE.md` (lignes 182-184).
   - Harmoniser la sous-section *Lancement direct sans Docker & bonnes pratiques production* entre FR et EN (et dans l'exemple on-premise de `GUIDE_UTILISATEUR.md:310-314`, ajouter explicitement `export IDHALL_ALLOW_PRIVATE_NETWORKS="true"` avec avertissement réseau interne uniquement, et ajouter l'équivalent dans `USER_GUIDE.md`).
2. **Ajout des fonctionnalités `v0.4.0` dans les deux guides**
   - Section *Niveau Intermédiaire / Intermediate Level* :
     - Ajouter une sous-section **Pièces jointes binaires / Binary Attachments (`idhall_upload_resource`)** couvrant les 6 cibles (`idea` avec `field` obligatoire, `opportunity-analysis`, `action-plan-task` avec `task_id` obligatoire, `plan`, `event`, `risk`) et la limite par défaut de 25 MiB (`IDHALL_MAX_UPLOAD_BYTES`).
     - Mentionner les garde-fous `v0.4.0` : confirmation orthographique ciblée des noms propres / mots incertains avant écriture en texte libre, et extraction automatique d'actions sur les contributions (`W6` via la skill `idhall`).
3. **Correction et complétude de la matrice des 19 variables d'environnement (FR & EN identiques)**
   - Corriger la description de `IDHALL_API_TOKEN` : préciser qu'en mode HTTP (`streamable-http` / `sse`), le repli sur `IDHALL_API_TOKEN` est **refusé par défaut même si `Authorization` est absent** (sauf `MCP_ALLOW_ENV_TOKEN_IN_HTTP=true`).
   - Harmoniser et documenter l'ensemble des **19 variables runtime** regroupées par catégorie (Authentification & Tenant, Sécurité SSRF & Lecture seule, Transport HTTP & Garde-fous DoS/DNS-rebinding, Limites & Formats, Catalogue & Audit) :

| Variable | Défaut | Source vérifiée |
| :--- | :--- | :--- |
| `IDHALL_API_TOKEN` | — | `auth.py:226` |
| `IDHALL_BASE_URL` | Claim JWT `iss` | `auth.py:248` |
| `IDHALL_ALLOWED_HOSTS` | `*.idhall.com` (ou hôte `IDHALL_BASE_URL`) | `auth.py:99` |
| `IDHALL_ALLOW_PRIVATE_NETWORKS` | `false` | `auth.py:133` |
| `IDHALL_ALLOW_CUSTOM_PORTS` | `false` | `auth.py:187` |
| `IDHALL_ALLOW_BASE_URL_OVERRIDE` | `false` | `auth.py:255` |
| `IDHALL_READ_ONLY` | `false` | `client.py:115` |
| `IDHALL_LANGUAGE` | `fr` | `auth.py:274` |
| `IDHALL_TIMEZONE` | — | `auth.py:279` |
| `IDHALL_REFERENCE_JSON` | `docs/idhall_api_reference.json` | `catalog.py:16` |
| `IDHALL_MAX_UPLOAD_BYTES` | `26214400` (25 MiB) | `client.py:69` |
| `IDHALL_MAX_RESPONSE_BYTES` | `20971520` (20 MiB) | `client.py:76` |
| `MCP_TRANSPORT` | `stdio` (`streamable-http` en Docker) | `server.py:1533` |
| `MCP_HOST` | `127.0.0.1` (`0.0.0.0` en Docker) | `server.py:1538` |
| `MCP_PORT` | `8000` | `server.py:1544` |
| `MCP_AUDIT_LOG` | `true` | `client.py:31` |
| `MCP_ALLOW_ENV_TOKEN_IN_HTTP` | `false` | `auth.py:223` |
| `MCP_ALLOWED_ORIGINS` | — (même `Host` autorisé) | `server.py:1460` |
| `MCP_MAX_HTTP_BODY_BYTES` | Calculé depuis `IDHALL_MAX_UPLOAD_BYTES` (~35,3 MiB) | `server.py:1440` |

   - Ajouter dans la table *Dépannage / Troubleshooting* les cas `IDHALL_READ_ONLY=true` (`HTTP 403`), `X-IDhall-Base-Url` ≠ `iss` (`IDHALL_ALLOW_BASE_URL_OVERRIDE`), et blocage `Origin` (`HTTP 403`) / `Payload Too Large` (`HTTP 413`).

---

### Phase 4 — Alignement Infra, Guides Docker/Portainer & `server.json`
1. **`docs/DOCKER_PORTAINER_GUIDE.md` & `docs/GUIDE_DOCKER_PORTAINER.md`**
   - Mettre à jour tous les exemples `/health` de `"version":"0.1.0"` vers `"version":"0.4.0"` (`DOCKER_PORTAINER_GUIDE.md:48,150`, `GUIDE_DOCKER_PORTAINER.md:58,199`).
   - Corriger le nom du package GHCR de `mcp-idhall` vers `mcpidhall` dans la FAQ (`DOCKER_PORTAINER_GUIDE.md:177`, `GUIDE_DOCKER_PORTAINER.md:231`) et retirer la consigne obsolète `remplacez <votre-user>` (`GUIDE_DOCKER_PORTAINER.md:17`).
   - Passer les exemples CLI et Portainer Option 1 de `-p 8000:8000` / `"8000:8000"` à `-p 127.0.0.1:8000:8000` / `"127.0.0.1:8000:8000"` (aligné avec `README.md` et `docker-compose.yml`), avec un encadré explicite :
     - Si Nginx Proxy Manager est sur le **même serveur** : privilégier l'Option 2 (réseau Docker NPM, 0 port exposé) ou `127.0.0.1:8000:8000`.
     - Si NPM ou des clients tournent sur un **autre hôte du LAN** : remplacer par `"<IP_LAN_SERVEUR>:8000:8000"` ou `"8000:8000"` (protégé par pare-feu).
2. **`docker-compose.yml` & `.env.docker.example`**
   - Dans `docker-compose.yml`, relayer les 7 variables manquantes :
     - `MCP_AUDIT_LOG: "${MCP_AUDIT_LOG:-true}"`
     - `MCP_ALLOWED_ORIGINS: "${MCP_ALLOWED_ORIGINS:-}"`
     - `MCP_MAX_HTTP_BODY_BYTES: "${MCP_MAX_HTTP_BODY_BYTES:-}"`
     - `IDHALL_MAX_UPLOAD_BYTES: "${IDHALL_MAX_UPLOAD_BYTES:-}"`
     - `IDHALL_MAX_RESPONSE_BYTES: "${IDHALL_MAX_RESPONSE_BYTES:-}"`
     - `IDHALL_ALLOW_CUSTOM_PORTS: "${IDHALL_ALLOW_CUSTOM_PORTS:-false}"`
     - `IDHALL_ALLOW_BASE_URL_OVERRIDE: "${IDHALL_ALLOW_BASE_URL_OVERRIDE:-false}"`
   - Dans `.env.docker.example`, ajouter `# IDHALL_MAX_UPLOAD_BYTES=26214400` dans le bloc de tuning optionnel.
3. **`server.json`**
   - Conserver `"version": "0.4.0"` et `ghcr.io/smilebob/mcpidhall:0.4.0` (requis par `test_version_consistency_across_project_manifests`).
   - Compléter `packages[0].environmentVariables` (toutes `isRequired: false`, `isSecret: false`) avec `IDHALL_BASE_URL`, `MCP_AUDIT_LOG`, `MCP_ALLOWED_ORIGINS`, `IDHALL_ALLOW_CUSTOM_PORTS`, `IDHALL_ALLOW_BASE_URL_OVERRIDE`, `IDHALL_MAX_UPLOAD_BYTES`, `IDHALL_MAX_RESPONSE_BYTES`, `MCP_MAX_HTTP_BODY_BYTES`.
4. **Vérification explicite de `docs/ANTIGRAVITY_SETUP_PROMPT.md` & fiches sécurité (`SECURITY.md`, `IT_SECURITY_BRIEF.md`, `DSI_SECURITY_BRIEF.md`)**
   - Relecture pré-commit confirmant la cohérence des transports (`streamable-http` / `stdio`), de la liste des 5 fichiers de skill, des chemins d'installation et des valeurs par défaut sécurité.

---

### Phase 5 — Garde-fous automatisés, Hygiène & `CHANGELOG.md`
1. **`tests/test_repo_contract.py`**
   - Étendre `test_zero_tenant_or_secret_leakage_across_tracked_files()` pour scanner également :
     - `EGM.md`, `src/EGM.md`, `src/mcp_idhall/EGM.md`, `scripts/EGM.md`
     - `*sorted((REPO_ROOT / "docs").rglob("*.md"))` (couvrant `docs/egm/*.md` et `docs/plans/*.md`, en excluant `docs/HANDOVER.md` si présent localement).
   - Ajouter un test `test_egm_contracts_exist_and_relative_links_resolve()` vérifiant la présence des 4 `EGM.md` et la validité de chaque lien Markdown relatif (`./...`) qu'ils contiennent.
   - Ajouter un test `test_docs_have_no_stale_health_version_or_wrong_ghcr_slug()` vérifiant dans `README*.md`, `llms.txt` et `docs/*.md` :
     - que tout exemple JSON `{"status":"ok","service":"mcp-idhall","version":"X.Y.Z"}` correspond à `__version__`,
     - qu'aucune référence `ghcr.io/.*/mcp-idhall` ni `Packages > mcp-idhall` ne réapparaît.
2. **`tests/test_docker_and_scripts.py`**
   - Étendre `test_docker_compose_hardening_invariants()` pour vérifier le relais dans `docker-compose.yml` des variables `MCP_AUDIT_LOG`, `MCP_ALLOWED_ORIGINS`, `MCP_MAX_HTTP_BODY_BYTES`, `IDHALL_MAX_UPLOAD_BYTES`, `IDHALL_MAX_RESPONSE_BYTES`, `IDHALL_ALLOW_CUSTOM_PORTS`, `IDHALL_ALLOW_BASE_URL_OVERRIDE`.
3. **`.agents/rules/mcpidhall-hygiene.md`**
   - Ajouter à la règle 4 :
     - Vérifier la cohérence des contrats `EGM.md` (`EGM.md`, `src/EGM.md`, `src/mcp_idhall/EGM.md`, `scripts/EGM.md`) lors de toute évolution d'interface, d'invariant ou d'effet de bord.
     - Archiver les drift reports dans `docs/egm/` et maintenir `docs/HANDOVER.md` hors suivi Git (`.gitignore`).
4. **`CHANGELOG.md`**
   - Sous `## [Unreleased]`, ajouter une entrée concise `### Documentation` / `### Changed` récapitulant l'ajout des contrats EGM, l'archivage du drift report, l'alignement FR/EN des guides, le relais `docker-compose.yml` / `server.json` et les nouveaux tests de contrat.

---

## 5. Arbitrage du Drift Report (`docs/egm/2026-12-31_DRIFT_REPORT.md`)

Décision verrouillée : les **3 `Medium`** sont reportés en **Seau `(C)` Plus tard** (`Design correction`), et les **5 `Low`** sont **acceptés définitivement tels quels** (`Accept deviation`) pour préserver la concision des contrats `EGM.md` :

| # | Priorité | Décision | Fichier cible | Sujet |
| :-: | :---: | :---: | :--- | :--- |
| 1 | **Medium** | **Seau (C) — Corriger plus tard** | `src/mcp_idhall/EGM.md:102` | Préciser `max_retries` = nombre total de tentatives (défaut `4`) et documenter les enveloppes de retour HTTP `204`/vide et non-JSON (`client.py:225-248,285-291`). |
| 2 | **Medium** | **Seau (C) — Corriger plus tard** | `src/mcp_idhall/EGM.md:26,94` | Documenter la précédence `X-IDhall-Base-Url` → `IDHALL_BASE_URL` → JWT `iss`, le fallback `Accept-Language`/`IDhall-Timezone` et l'acceptation d'un JWT nu (`auth.py:216-220,265-282`). |
| 3 | **Medium** | **Seau (C) — Corriger plus tard** | `src/mcp_idhall/EGM.md:16-17,112` | Documenter les règles exactes d'`is_origin_allowed` (pass-through sans `Origin`, matching `Host`, `*`) et la formule par défaut de `get_max_http_body_bytes` (`server.py:1438-1467,1486-1487`). |
| 4 | **Low** | **Accept deviation (garder tel quel)** | `src/mcp_idhall/EGM.md:31,97-100` | Sérialisation URL de `props`/booléens (`client.py:330,342-348`) et fallback insensible à la casse de `get_endpoint_spec` (`catalog.py:61-68`). |
| 5 | **Low** | **Accept deviation (garder tel quel)** | `src/mcp_idhall/EGM.md:108-111` | Bornes Pydantic des outils tâches, progrès, contributions et tags (`server.py:362-1203`). |
| 6 | **Low** | **Accept deviation (garder tel quel)** | `scripts/EGM.md:40` | Troncature `query_params[:6]` sans suffixe `(+N)` (`build_docs_and_openapi.py:502-522`). |
| 7 | **Low** | **Accept deviation (garder tel quel)** | `scripts/EGM.md:10,45` | En-têtes fixes `Accept: application/json` et `Accept-Language: fr` (`fetch_idhall_reference.py:84-88`). |
| 8 | **Low** | **Accept deviation (garder tel quel)** | `EGM.md:47-50` | Lectures `.env` déjà mentionnées en `Global Invariants` (`EGM.md:45`). |

---

## 6. Gate de vérification finale (avant tout commit/push)

Une fois le plan exécuté, valider zéro erreur sur l'intégralité de la gate définie dans `.agents/rules/mcpidhall-hygiene.md` :

```bash
uv run ruff check src tests scripts
uv run mypy src
uv run pip-audit --skip-editable
uv run pytest -v --cov=mcp_idhall --cov-report=term-missing
git status -sb
```

**Critères d'acceptation :**
- [ ] `git status -sb` n'affiche ni `.coverage`, ni `docs/HANDOVER.md`, ni modification dans `src/mcp_idhall/*.py` ou `scripts/*.py`.
- [ ] Les 4 `EGM.md` sont intacts et validés par `test_egm_contracts_exist_and_relative_links_resolve` + scan anti-fuite.
- [ ] `docs/egm/2026-12-31_DRIFT_REPORT.md` est archivé tel quel et passe le scan anti-fuite.
- [ ] Zéro occurrence résiduelle de `"version":"0.1.0"` ou du slug GHCR `mcp-idhall` dans la documentation.
- [ ] Parité complète FR/EN sur les 19 variables d'environnement et les fonctionnalités `v0.4.0` entre `USER_GUIDE.md` et `GUIDE_UTILISATEUR.md`.
- [ ] `ruff`, `mypy`, `pip-audit` et `pytest` (couverture `>= 95 %`, incluant `test_repo_contract.py`, `test_docker_and_scripts.py` et `test_skill_integrity.py`) passent à 100 %.

---

## 7. Suivi opérationnel hors Git (rappel rattaché aux Seaux A & B)

- [x] **[Seau A — Sécu prod]** **Portainer :** vérifié le `2026-12-31` — `/health` répond `"version":"0.4.0"` (durcissement `v0.4.0` et patch `CVE-2026-53613` actifs ; montée optionnelle vers `:latest` / `0.4.1` suivie en section 8).
- [x] **[Seau B — Visibilité]** **Glama TDQS :** vérifié le `2026-12-31` — `TDQS Grade A 4.1/5.0` (34/34 outils A, `License A`, `Quality A`, `Maintenance B`, commit `6a59fca` indexé le `2026-12-16`).
- [x] **[Seau B — Communauté]** Suivi de la PR externe `awesome-mcp-servers` (`#22276`) — vérifié le `2026-12-31` (`OPEN`, `CLEAN`, `check-submission` = `SUCCESS`, 0 changement demandé ; basculée en veille passive **Seau C**).

---

## 8. Clôture & Triage final `v0.4.1` (2026-12-31)

- **Écarté / déjà livré depuis `6a59fca` :**
  - Alignement doc/EGM/infra/contrats (`4332e6c`), résolution des 3 `Medium` du drift report (`7d7db22`), site SEO/GEO bilingue (`bc90d96`), release `v0.4.1` (`2ea9a98`), refresh complet des 208 endpoints live avec anonymisation (`b5a0f11`), PRs Dependabot `#15`–`#18` (`8521a2c`), alignment wording checkpoint EGM (`d6a9b54`), Glama TDQS Grade A (`4.1/5.0`), Portainer `0.4.0` en production.
- **Garder tel quel :**
  - **5 `Low`** du drift report (`docs/egm/2026-12-31_DRIFT_REPORT.md`) maintenus en `Accept deviation`.
  - **4 comportements latents** (`auth.py` DNS fail-open hors-ligne, `server.py` `int(MCP_PORT)`, `build_docs_and_openapi.py` titre `208`, `Dockerfile` `OS_PATCH_REV=2026-12-10`) conservés tant qu'aucun incident réel n'apparaît.
- **Classement final en 3 seaux :**
  - **Seau (A) — Exploitation / hygiène :**
    - [x] Clôture documentaire (`docs/HANDOVER.md` sur `v0.4.1`, ce plan clôturé, changement OpenSpec `seau-b-visibility-distribution` archivé sous `openspec/changes/archive/2026-12-31-seau-b-visibility-distribution`).
    - [ ] **[Hors Git — Portainer]** Monter le conteneur distant de `0.4.0` vers `ghcr.io/smilebob/mcpidhall:latest` (`0.4.1` + `fastmcp 4.2.12` + `User.process`) via *Pull and redeploy* *(non bloquant)*.
  - **Seau (B) — Prochaine feature :** Aucune feature urgente (projet mature en `v0.4.1`).
  - **Seau (C) — Plus tard :** Veille passive PR `awesome-mcp-servers#22276`, publication PyPI (`uvx mcp-idhall`), nouveaux outils MCP dédiés (audits, opportunité, sections plan d'action, contacts parties prenantes, `user-registration-requests`), future release `v0.4.2`/`v0.5.0` et maintenance courante.
