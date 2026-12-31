"""Bilingual (EN/FR) SEO/GEO content, API clusters, MCP tools, client guides, and FAQ."""

from __future__ import annotations

from typing import Any

# 10 API domain clusters covering 100% of the 37 DOMAIN_LABELS keys in build_docs_and_openapi.py
# and all 208 IDhall REST API v1 endpoints.
DOMAIN_CLUSTERS: list[dict[str, Any]] = [
    {
        "slug": "initiatives",
        "domain_keys": [
            "ideas",
            "idea-selections",
            "idea-submission-guidances",
            "idea-rejection-reasons",
        ],
        "mcp_tools": [
            "idhall_list_ideas",
            "idhall_count_ideas",
            "idhall_get_idea",
            "idhall_get_idea_input_availability",
            "idhall_create_idea",
            "idhall_create_idea_draft",
            "idhall_publish_idea_draft",
            "idhall_update_idea",
            "idhall_delete_idea",
            "idhall_upload_resource",
            "idhall_list_reference_items",
        ],
        "en": {
            "nav": "Initiatives (Ideas)",
            "title": "IDhall Initiatives & Ideas REST API v1 — MCPIdhall",
            "meta": "Complete reference for IDhall initiatives, drafts, selections, submission guidances, and rejection reasons REST API v1 endpoints with MCP tools.",
            "intro": "Manage the complete lifecycle of IDhall initiatives (ideas): search, filter, count, inspect form availability, create and publish drafts, attach binary resources, and manage selections or rejection reasons.",
            "use_cases": [
                "List and count open continuous-improvement initiatives by plan, site, or status.",
                "Create a structured draft initiative with target plan and publish it after team review.",
                "Query `post-input-availability` before submitting to match mandatory tenant fields.",
            ],
            "prompt": "List the 5 latest initiatives in the Continuous Improvement plan and show their status and owner.",
        },
        "fr": {
            "nav": "Initiatives (Idées)",
            "title": "API REST IDhall v1 — Initiatives & Idées — MCPIdhall",
            "meta": "Référence complète des endpoints API REST IDhall v1 pour les initiatives, brouillons, sélections, aides à la déclaration et motifs de refus.",
            "intro": "Pilotez tout le cycle de vie des initiatives (idées) IDhall : recherche, filtrage, comptage, disponibilité des champs, création et publication de brouillons, pièces jointes, sélections et motifs de non-recevabilité.",
            "use_cases": [
                "Lister et compter les initiatives ouvertes par axe, site, service ou statut.",
                "Créer un brouillon structuré puis le publier après validation métier.",
                "Interroger `post-input-availability` avant création pour respecter les champs obligatoires.",
            ],
            "prompt": "Liste les 5 dernières initiatives de l'axe Amélioration Continue avec leur statut et leur porteur.",
        },
    },
    {
        "slug": "workflow",
        "domain_keys": ["ideas:stages", "ideas:audits"],
        "mcp_tools": [
            "idhall_get_idea_stage",
            "idhall_transition_idea_stage",
            "idhall_api_request",
        ],
        "en": {
            "nav": "Workflow & Audits",
            "title": "IDhall Workflow Stages & Audits API v1 — MCPIdhall",
            "meta": "Automate IDhall initiative workflow transitions (standby, expertise, approval, rejection, close, cancel) and effectiveness audits via REST API v1 and MCP.",
            "intro": "Inspect current workflow stages, execute any of the 10 forward transitions or cancel the active stage, and track post-implementation effectiveness audits in IDhall.",
            "use_cases": [
                "Check an initiative's current workflow stage and eligible next transitions.",
                "Put an initiative on standby, request details or expertise, approve, or close it safely.",
                "Review effectiveness audits scheduled after implementation completion.",
            ],
            "prompt": "Show the current workflow stage of initiative #42 and tell me which transition actions are available.",
        },
        "fr": {
            "nav": "Workflow & Audits",
            "title": "API REST IDhall v1 — Workflow & Audits — MCPIdhall",
            "meta": "Automatisez les transitions de workflow IDhall (attente, expertise, approbation, refus, clôture, annulation) et les vérifications d'efficacité.",
            "intro": "Consultez le stade de traitement courant, exécutez l'une des 10 transitions métier ou l'annulation du stade actif, et suivez les vérifications d'efficacité post-mise en œuvre.",
            "use_cases": [
                "Vérifier le stade actuel d'une initiative avant de proposer une transition.",
                "Mettre en attente, demander des précisions/expertises, approuver ou clôturer une initiative.",
                "Piloter les vérifications d'efficacité après la fin de mise en œuvre.",
            ],
            "prompt": "Affiche le stade de traitement actuel de l'initiative #42 et les transitions possibles.",
        },
    },
    {
        "slug": "action-plans",
        "domain_keys": [
            "ideas:implementation",
            "ideas:action-plan",
            "action-plan-templates",
            "phases-templates",
        ],
        "mcp_tools": [
            "idhall_get_idea_implementation",
            "idhall_update_idea_implementation_progress",
            "idhall_list_action_plan_tasks",
            "idhall_create_action_plan_task",
            "idhall_update_action_plan_task",
            "idhall_update_task_progress",
            "idhall_delete_action_plan_task",
            "idhall_upload_resource",
            "idhall_list_reference_items",
        ],
        "en": {
            "nav": "Action Plans",
            "title": "IDhall Action Plans & Implementation API v1 — MCPIdhall",
            "meta": "Reference for IDhall implementation tracking, action plan tasks, progress updates, task attachments, action-plan templates, and phase templates.",
            "intro": "Drive execution with IDhall action plans: manage phases, sections, and tasks, update task and initiative implementation progress, upload evidence files, and reuse templates.",
            "use_cases": [
                "List action plan tasks and identify overdue items or missing owners.",
                "Create, update, and record progress on tasks directly from meeting notes.",
                "Reuse standardized `action-plan-templates` and `phases-templates` across projects.",
            ],
            "prompt": "List all tasks in initiative #42's action plan and summarize which ones are behind schedule.",
        },
        "fr": {
            "nav": "Plans d'action",
            "title": "API REST IDhall v1 — Plans d'action & Exécution — MCPIdhall",
            "meta": "Référence complète pour le suivi de mise en œuvre IDhall, les tâches de plan d'action, les avancements, modèles de plan et plans de phases.",
            "intro": "Pilotez l'exécution opérationnelle dans IDhall : gérez phases, lots et tâches, mettez à jour les avancements de tâche et d'initiative, joignez des justificatifs et réutilisez vos modèles.",
            "use_cases": [
                "Lister les tâches d'un plan d'action et repérer les retards ou tâches sans pilote.",
                "Créer et mettre à jour des tâches à partir d'un compte-rendu de réunion.",
                "Exploiter les modèles `action-plan-templates` et `phases-templates`.",
            ],
            "prompt": "Liste les tâches du plan d'action de l'initiative #42 et résume celles en retard.",
        },
    },
    {
        "slug": "collaboration",
        "domain_keys": [
            "ideas:contributions",
            "ideas:memo",
            "ideas:tags",
            "ideas:opportunity-analysis",
        ],
        "mcp_tools": [
            "idhall_list_idea_contributions",
            "idhall_add_idea_contribution",
            "idhall_get_idea_memo",
            "idhall_set_idea_memo",
            "idhall_get_idea_tags",
            "idhall_manage_idea_tags",
            "idhall_get_opportunity_analysis",
            "idhall_upload_resource",
        ],
        "en": {
            "nav": "Collaboration & Memos",
            "title": "IDhall Contributions, Memos, Tags & Opportunity API — MCPIdhall",
            "meta": "Explore IDhall REST API v1 endpoints for initiative contributions, private/team memos, tags, and opportunity analysis with typed MCP tools.",
            "intro": "Centralize stakeholder feedback, add structured contributions (with automatic action extraction via the `idhall` agent skill), maintain memos, manage tags, and read opportunity analyses.",
            "use_cases": [
                "Turn a meeting transcript into a contribution plus deduplicated action-plan task proposals.",
                "Update an initiative memo with executive synthesis and next checkpoints.",
                "Standardize initiative categorization with `add`, `replace`, or `remove` tag operations.",
            ],
            "prompt": "Summarize the latest contributions on initiative #42 and update its memo with the key decisions.",
        },
        "fr": {
            "nav": "Collaboration & Mémo",
            "title": "API REST IDhall v1 — Contributions, Mémo & Tags — MCPIdhall",
            "meta": "Explorez les endpoints API REST IDhall v1 pour les contributions, mémos, tags et analyses d'opportunité avec les outils MCP typés.",
            "intro": "Centralisez les retours terrain, ajoutez des contributions structurées (avec extraction automatique d'actions via la skill `idhall`), tenez à jour les mémos, gérez les tags et consultez les analyses d'opportunité.",
            "use_cases": [
                "Transformer un compte-rendu en contribution + propositions de tâches sans doublon.",
                "Mettre à jour le mémo d'une initiative avec la synthèse exécutive.",
                "Normaliser les tags d'une initiative (`add`, `replace`, `remove`).",
            ],
            "prompt": "Résume les dernières contributions de l'initiative #42 et mets à jour son mémo avec les décisions prises.",
        },
    },
    {
        "slug": "strategy-plans",
        "domain_keys": ["plans", "perspectives", "categories", "classes"],
        "mcp_tools": [
            "idhall_list_reference_items",
            "idhall_upload_resource",
            "idhall_api_request",
        ],
        "en": {
            "nav": "Strategy & Plans",
            "title": "IDhall Plans, Perspectives & Taxonomies API v1 — MCPIdhall",
            "meta": "IDhall REST API v1 endpoints for strategic plans (axes), perspectives, categories, and classes (typologies) powering portfolio governance.",
            "intro": "Query and manage the strategic backbone of your IDhall workspace: innovation plans, balanced perspectives, classification categories, and typologies.",
            "use_cases": [
                "Fetch valid `plan`, `category`, and `class` IDs before creating initiatives.",
                "Attach supporting documents directly to a strategic plan via `idhall_upload_resource`.",
                "Audit portfolio taxonomy consistency across active IDhall plans.",
            ],
            "prompt": "List all active plans, perspectives, and categories in our IDhall instance.",
        },
        "fr": {
            "nav": "Axes & Stratégie",
            "title": "API REST IDhall v1 — Axes, Perspectives & Catégories — MCPIdhall",
            "meta": "Endpoints API REST IDhall v1 pour les axes stratégiques (plans), perspectives, catégories et typologies (classes).",
            "intro": "Consultez et administrez l'ossature stratégique de votre espace IDhall : axes d'amélioration, perspectives, catégories et typologies d'initiatives.",
            "use_cases": [
                "Récupérer les identifiants `plan`, `category` et `class` avant toute création d'initiative.",
                "Joindre une pièce jointe à un axe via `idhall_upload_resource`.",
                "Auditer la cohérence de la taxonomie entre les différents axes.",
            ],
            "prompt": "Liste tous les axes, perspectives et catégories actifs dans notre instance IDhall.",
        },
    },
    {
        "slug": "organization-sites",
        "domain_keys": ["sites", "organizations", "processes", "products"],
        "mcp_tools": ["idhall_list_reference_items", "idhall_api_request"],
        "en": {
            "nav": "Organization & Sites",
            "title": "IDhall Sites, Organizations, Processes & Products API — MCPIdhall",
            "meta": "Full reference for IDhall organizational catalogs: sites, departments/organizations, business processes, and products in REST API v1.",
            "intro": "Map every initiative to the right operational scope using IDhall's organizational catalogs: physical sites, departments (organizations), business processes, and products.",
            "use_cases": [
                "Resolve site and department IDs by name before creating or filtering initiatives.",
                "Link Lean/DMAIC initiatives to affected processes and product lines.",
                "Export clean organizational reference tables for BI reporting.",
            ],
            "prompt": "Search our IDhall sites and organizations matching 'Lyon' or 'Quality'.",
        },
        "fr": {
            "nav": "Organisation & Sites",
            "title": "API REST IDhall v1 — Sites, Services & Processus — MCPIdhall",
            "meta": "Référence complète des référentiels organisationnels IDhall : sites, services (organisations), processus et produits.",
            "intro": "Rattachez chaque initiative au bon périmètre opérationnel grâce aux référentiels IDhall : sites, services, processus métier et produits.",
            "use_cases": [
                "Retrouver rapidement l'ID d'un site ou d'un service par son libellé.",
                "Associer les initiatives Lean/DMAIC aux processus et gammes produits concernés.",
                "Exporter des tables de référence propres pour le reporting BI.",
            ],
            "prompt": "Recherche les sites et services IDhall correspondant à « Qualité » ou « Lyon ».",
        },
    },
    {
        "slug": "risks-grc",
        "domain_keys": [
            "risks",
            "risk-types",
            "events",
            "event-types",
            "stakeholders",
            "stakeholder-types",
        ],
        "mcp_tools": [
            "idhall_list_reference_items",
            "idhall_upload_resource",
            "idhall_api_request",
        ],
        "en": {
            "nav": "Risks & GRC",
            "title": "IDhall Risks, Events & Stakeholders GRC API v1 — MCPIdhall",
            "meta": "Access IDhall GRC catalogs via REST API v1 and MCP: risks, risk types, triggering events, event types, stakeholders, and stakeholder types.",
            "intro": "Connect governance, risk, and compliance (GRC) workflows with AI assistants using IDhall's risk, event, and stakeholder endpoints — including binary attachment uploads.",
            "use_cases": [
                "Cross-check open initiatives against registered risks and triggering events.",
                "Attach incident reports or risk assessments via `idhall_upload_resource`.",
                "Map stakeholders and stakeholder types for impact analysis.",
            ],
            "prompt": "List all risk types and the 10 most recent triggering events recorded in IDhall.",
        },
        "fr": {
            "nav": "Risques & GRC",
            "title": "API REST IDhall v1 — Risques, Évènements & GRC — MCPIdhall",
            "meta": "Accédez aux référentiels GRC IDhall via API REST v1 et MCP : risques, types de risque, évènements générateurs et parties prenantes.",
            "intro": "Connectez vos démarches GRC (gouvernance, risques, conformité) à vos assistants IA via les endpoints risques, évènements et parties prenantes d'IDhall, pièces jointes incluses.",
            "use_cases": [
                "Croiser les initiatives en cours avec les risques et évènements générateurs.",
                "Joindre des comptes-rendus d'incident ou analyses de risque via `idhall_upload_resource`.",
                "Cartographier les parties prenantes et leurs typologies.",
            ],
            "prompt": "Liste les types de risque et les 10 derniers évènements générateurs enregistrés dans IDhall.",
        },
    },
    {
        "slug": "evaluation",
        "domain_keys": ["eval-scales", "eval-units"],
        "mcp_tools": ["idhall_list_reference_items", "idhall_api_request"],
        "en": {
            "nav": "Evaluation & Metrics",
            "title": "IDhall Evaluation Scales & Units REST API v1 — MCPIdhall",
            "meta": "Query IDhall evaluation scales and measurement units in REST API v1 to score initiatives, quantify ROI, and standardize impact tracking.",
            "intro": "Retrieve the exact scoring scales and quantitative units configured in your IDhall tenant so AI-assisted opportunity analyses and KPIs remain accurate.",
            "use_cases": [
                "Inspect available rating scales (`eval-scales`) before evaluating an initiative.",
                "Normalize savings and KPI units (`eval-units`) in portfolio summaries.",
            ],
            "prompt": "List all evaluation scales and measurement units configured in IDhall.",
        },
        "fr": {
            "nav": "Évaluation & Mesures",
            "title": "API REST IDhall v1 — Échelles & Unités de mesure — MCPIdhall",
            "meta": "Interrogez les échelles d'évaluation et unités de mesure IDhall (API REST v1) pour qualifier l'impact et le ROI des initiatives.",
            "intro": "Récupérez les échelles de notation et unités quantitatives configurées dans votre instance IDhall pour fiabiliser vos analyses d'opportunité et indicateurs.",
            "use_cases": [
                "Consulter les échelles de notation (`eval-scales`) avant de qualifier une initiative.",
                "Normaliser les unités de gain (`eval-units`) dans vos synthèses portefeuille.",
            ],
            "prompt": "Liste toutes les échelles d'évaluation et unités de mesure configurées dans IDhall.",
        },
    },
    {
        "slug": "users-access",
        "domain_keys": ["users", "user-profiles", "user-registration-requests"],
        "mcp_tools": [
            "idhall_whoami",
            "idhall_list_users",
            "idhall_get_user",
            "idhall_list_reference_items",
            "idhall_api_request",
        ],
        "en": {
            "nav": "Users & RBAC",
            "title": "IDhall Users, Profiles & Registration API v1 — MCPIdhall",
            "meta": "Search IDhall users, inspect access profiles (RBAC), check current JWT identity with idhall_whoami, and review user registration requests.",
            "intro": "Respect strict per-user RBAC while resolving real user IDs for approvers, pilots, and task owners, inspecting access profiles, and managing registration requests.",
            "use_cases": [
                "Verify active identity and tenant version with `idhall_whoami`.",
                "Resolve exact user IDs before assigning an approver or action-plan owner.",
                "Audit configured `user-profiles` and pending registration requests.",
            ],
            "prompt": "Who am I in IDhall, and find the user ID for our Quality Manager?",
        },
        "fr": {
            "nav": "Utilisateurs & RBAC",
            "title": "API REST IDhall v1 — Utilisateurs & Profils d'accès — MCPIdhall",
            "meta": "Recherchez des utilisateurs IDhall, consultez les profils d'accès (RBAC), vérifiez l'identité JWT avec idhall_whoami et gérez les demandes d'inscription.",
            "intro": "Respectez strictement le RBAC par utilisateur tout en retrouvant les vrais IDs pour les approbateurs, pilotes et responsables de tâche, ainsi que les profils d'accès et demandes d'inscription.",
            "use_cases": [
                "Vérifier l'identité active et la version IDhall avec `idhall_whoami`.",
                "Retrouver l'ID exact d'un utilisateur avant d'assigner un pilote ou un approbateur.",
                "Consulter les `user-profiles` et les demandes d'inscription en attente.",
            ],
            "prompt": "Qui suis-je dans IDhall, et quel est l'ID du responsable Qualité ?",
        },
    },
    {
        "slug": "system-reference",
        "domain_keys": ["about", "reference", "locale-settings", "countries"],
        "mcp_tools": [
            "idhall_about",
            "idhall_search_endpoints",
            "idhall_get_endpoint_spec",
            "idhall_list_reference_items",
        ],
        "en": {
            "nav": "System & Reference",
            "title": "IDhall About, Introspection & Locale API v1 — MCPIdhall",
            "meta": "IDhall REST API v1 metadata endpoints: /about version info, /reference/endpoints introspection, locale-settings timezones, and countries catalog.",
            "intro": "Bootstrap any IDhall integration cleanly with server metadata, live endpoint introspection schemas, supported timezones/locales, and country codes.",
            "use_cases": [
                "Inspect IDhall application and API version via `idhall_about`.",
                "Search all 208 endpoints locally with zero network calls (`idhall_search_endpoints`).",
                "List supported timezones for the `IDHALL_TIMEZONE` header and country codes.",
            ],
            "prompt": "Show the IDhall version and search the local catalog for endpoints related to 'audits'.",
        },
        "fr": {
            "nav": "Système & Introspection",
            "title": "API REST IDhall v1 — Système, Introspection & Pays — MCPIdhall",
            "meta": "Endpoints système IDhall REST API v1 : métadonnées /about, introspection /reference/endpoints, fuseaux horaires locale-settings et référentiel countries.",
            "intro": "Initialisez proprement toute intégration IDhall grâce aux métadonnées serveur, au schéma d'introspection des endpoints, aux fuseaux horaires et au référentiel des pays.",
            "use_cases": [
                "Vérifier la version IDhall et la version API via `idhall_about`.",
                "Rechercher instantanément dans les 208 endpoints sans appel réseau (`idhall_search_endpoints`).",
                "Lister les fuseaux horaires compatibles avec `IDHALL_TIMEZONE` et les codes pays.",
            ],
            "prompt": "Affiche la version d'IDhall et recherche dans le catalogue local les endpoints liés aux « audits ».",
        },
    },
]

# All 34 MCP tools grouped into 8 categories (cross-checked against mcp_idhall.server in pytest).
MCP_TOOL_CATEGORIES: list[dict[str, Any]] = [
    {
        "en": "Identity & Discovery (4)",
        "fr": "Identité & Introspection (4)",
        "tools": [
            ("idhall_about", "read-only", "GET /api/v1/about", "Return IDhall application and API version metadata.", "Retourne les versions de l'application et de l'API IDhall."),
            ("idhall_whoami", "read-only", "GET /api/v1/users/{sub}", "Decode active JWT claims and fetch the authenticated user profile.", "Décode les claims du JWT actif et lit le profil utilisateur."),
            ("idhall_search_endpoints", "local", "Local catalog", "Search all 208 documented endpoints locally with zero API calls.", "Recherche dans les 208 endpoints en local (0 appel réseau)."),
            ("idhall_get_endpoint_spec", "read-only", "Local / GET /api/v1/reference/endpoints/{id}", "Inspect the full request/response schema for any endpoint ID.", "Inspecte le schéma complet requête/réponse d'un endpoint."),
        ],
    },
    {
        "en": "Initiatives CRUD & Drafts (9)",
        "fr": "Initiatives CRUD & brouillons (9)",
        "tools": [
            ("idhall_list_ideas", "read-only", "GET /api/v1/ideas", "List, filter, sort, and project IDhall initiatives.", "Liste, filtre, trie et projette les initiatives IDhall."),
            ("idhall_count_ideas", "read-only", "GET /api/v1/ideas/count", "Count initiatives matching optional filter criteria.", "Compte les initiatives selon des filtres optionnels."),
            ("idhall_get_idea", "read-only", "GET /api/v1/ideas/{id}", "Fetch a single initiative with selected fields.", "Lit une initiative précise avec les champs demandés."),
            ("idhall_get_idea_input_availability", "read-only", "GET /api/v1/ideas/post-input-availability", "Check required, optional, and locked fields before POST/PATCH.", "Vérifie les champs requis, optionnels ou verrouillés avant écriture."),
            ("idhall_create_idea", "write", "POST /api/v1/ideas", "Create a published initiative in a target plan.", "Crée une initiative publiée dans un axe donné."),
            ("idhall_create_idea_draft", "write", "POST /api/v1/ideas/draft", "Save a new initiative draft before final submission.", "Enregistre un brouillon d'initiative avant soumission."),
            ("idhall_publish_idea_draft", "write", "POST /api/v1/ideas/{id}/publish", "Publish an existing initiative draft into the workflow.", "Publie un brouillon d'initiative dans le workflow."),
            ("idhall_update_idea", "write", "PATCH /api/v1/ideas/{id}", "Partially update fields on an existing initiative.", "Met à jour partiellement les champs d'une initiative."),
            ("idhall_delete_idea", "destructive", "DELETE /api/v1/ideas/{id}", "Permanently delete an initiative (subject to RBAC).", "Supprime définitivement une initiative (selon droits RBAC)."),
        ],
    },
    {
        "en": "Workflow & Stages (2)",
        "fr": "Workflow & Traitement (2)",
        "tools": [
            ("idhall_get_idea_stage", "read-only", "GET /api/v1/ideas/{id}/stages/current", "Read the current workflow stage of an initiative.", "Lit le stade de traitement courant d'une initiative."),
            ("idhall_transition_idea_stage", "destructive", "POST/DELETE /api/v1/ideas/{id}/stages/*", "Execute any of 10 workflow transitions or cancel current stage.", "Exécute l'une des 10 transitions workflow ou annule le stade actif."),
        ],
    },
    {
        "en": "Implementation & Action Plans (7)",
        "fr": "Mise en œuvre & Plan d'action (7)",
        "tools": [
            ("idhall_get_idea_implementation", "read-only", "GET /api/v1/ideas/{id}/implementation", "Read implementation schedule and completion percentage.", "Lit le calendrier et le pourcentage de mise en œuvre."),
            ("idhall_update_idea_implementation_progress", "write", "POST /api/v1/ideas/{id}/implementation/progress", "Record implementation progress on an initiative.", "Met à jour l'avancement de mise en œuvre d'une initiative."),
            ("idhall_list_action_plan_tasks", "read-only", "GET /api/v1/ideas/{id}/action-plan/tasks", "List action plan tasks linked to an initiative.", "Liste les tâches du plan d'action d'une initiative."),
            ("idhall_create_action_plan_task", "write", "POST /api/v1/ideas/{id}/action-plan/tasks", "Create a new task in an initiative's action plan.", "Crée une tâche dans le plan d'action d'une initiative."),
            ("idhall_update_action_plan_task", "write", "PATCH /api/v1/ideas/{id}/action-plan/tasks/{task_id}", "Update task metadata, dates, or owner.", "Met à jour les métadonnées, dates ou pilote d'une tâche."),
            ("idhall_update_task_progress", "write", "POST /api/v1/ideas/{id}/action-plan/tasks/{task_id}/progress", "Update completion progress for a specific task.", "Met à jour l'avancement d'une tâche précise."),
            ("idhall_delete_action_plan_task", "destructive", "DELETE /api/v1/ideas/{id}/action-plan/tasks/{task_id}", "Delete an action plan task.", "Supprime une tâche du plan d'action."),
        ],
    },
    {
        "en": "Collaboration & Opportunity (7)",
        "fr": "Collaboration & Opportunité (7)",
        "tools": [
            ("idhall_list_idea_contributions", "read-only", "GET /api/v1/ideas/{id}/contributions", "Read discussion contributions posted on an initiative.", "Lit les contributions postées sur une initiative."),
            ("idhall_add_idea_contribution", "write", "POST /api/v1/ideas/{id}/contributions", "Post a new contribution comment on an initiative.", "Ajoute une contribution sur une initiative."),
            ("idhall_get_idea_memo", "read-only", "GET /api/v1/ideas/{id}/memo", "Read the rich memo note attached to an initiative.", "Lit la note mémo associée à une initiative."),
            ("idhall_set_idea_memo", "write", "PUT /api/v1/ideas/{id}/memo", "Replace or save the initiative memo note.", "Enregistre ou remplace le mémo d'une initiative."),
            ("idhall_get_idea_tags", "read-only", "GET /api/v1/ideas/{id}/tags", "List tags currently attached to an initiative.", "Liste les tags associés à une initiative."),
            ("idhall_manage_idea_tags", "write", "POST/PUT/DELETE /api/v1/ideas/{id}/tags", "Add, replace, or remove initiative tags.", "Ajoute, remplace ou retire des tags d'une initiative."),
            ("idhall_get_opportunity_analysis", "read-only", "GET /api/v1/ideas/{id}/opportunity-analysis", "Retrieve the opportunity analysis for an initiative.", "Lit l'analyse d'opportunité d'une initiative."),
        ],
    },
    {
        "en": "Users & Reference Data (3)",
        "fr": "Utilisateurs & Référentiels (3)",
        "tools": [
            ("idhall_list_users", "read-only", "GET /api/v1/users", "Search and list IDhall users for assignments and lookups.", "Recherche et liste les utilisateurs IDhall."),
            ("idhall_get_user", "read-only", "GET /api/v1/users/{id}", "Fetch details for a specific IDhall user ID.", "Lit le détail d'un utilisateur IDhall par son ID."),
            ("idhall_list_reference_items", "read-only", "GET /api/v1/{resource}", "Query any of 23 reference catalogs (plans, sites, risks, etc.).", "Interroge l'un des 23 référentiels (axes, sites, risques…)."),
        ],
    },
    {
        "en": "Binary Attachments (1)",
        "fr": "Pièces jointes binaires (1)",
        "tools": [
            ("idhall_upload_resource", "write", "POST /api/v1/.../resources", "Upload RFC 7578 multipart files to 6 IDhall targets.", "Téléverse des fichiers binaires multipart sur 6 cibles IDhall."),
        ],
    },
    {
        "en": "Universal Escape Hatch (1)",
        "fr": "Outil universel (1)",
        "tools": [
            ("idhall_api_request", "destructive", "GET/POST/PUT/PATCH/DELETE /api/v1/*", "Call any of the 208 IDhall REST API v1 endpoints directly.", "Appelle directement n'importe lequel des 208 endpoints IDhall v1."),
        ],
    },
]

# Dedicated AI client integration guides (EN & FR) with HowTo JSON-LD steps.
CLIENT_GUIDES: list[dict[str, Any]] = [
    {
        "slug": "claude",
        "en": {
            "nav": "Claude Desktop & Code",
            "title": "Connect Claude Desktop & Claude Code to IDhall — MCPIdhall",
            "meta": "Step-by-step guide to connect Claude Desktop and Claude Code to the IDhall REST API v1 (Humanperf) using MCPIdhall via uvx or remote HTTPS.",
            "h1": "Connect Claude Desktop & Claude Code to IDhall",
            "lead": "Run MCPIdhall locally with zero-clone `uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall` or connect over HTTPS to your shared Docker server using your personal IDhall JWT.",
            "config_path": "macOS: `~/Library/Application Support/Claude/claude_desktop_config.json` · Windows: `%APPDATA%\\Claude\\claude_desktop_config.json`",
            "steps": [
                ("Generate your IDhall JWT token", "Open IDhall and navigate to My Account > Login & Security > REST API authentication tokens. Copy your personal token (starts with eyJ...)."),
                ("Configure mcpServers.idhall", "Add MCPIdhall using uvx (stdio) for local use, or the Streamable HTTP URL for a team server."),
                ("Restart Claude & verify", "Restart Claude Desktop (or reload Claude Code) and run: 'Call idhall_whoami to verify my IDhall account.'"),
            ],
            "local_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "command": "uvx",\n      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],\n      "env": {\n        "IDHALL_API_TOKEN": "<your_idhall_jwt_token>"\n      }\n    }\n  }\n}',
            "remote_snippet": 'claude mcp add --transport http idhall https://mcp-idhall.your-domain.com/mcp \\\n  --header "Authorization: Bearer <your_idhall_jwt_token>"',
        },
        "fr": {
            "nav": "Claude Desktop & Code",
            "title": "Connecter Claude Desktop & Claude Code à IDhall — MCPIdhall",
            "meta": "Guide pas à pas pour connecter Claude Desktop et Claude Code à l'API REST IDhall v1 (Humanperf) avec MCPIdhall via uvx ou HTTPS distant.",
            "h1": "Connecter Claude Desktop & Claude Code à IDhall",
            "lead": "Lancez MCPIdhall localement sans clonage avec `uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall` ou connectez-vous en HTTPS à votre serveur Docker partagé avec votre jeton JWT IDhall.",
            "config_path": "macOS : `~/Library/Application Support/Claude/claude_desktop_config.json` · Windows : `%APPDATA%\\Claude\\claude_desktop_config.json`",
            "steps": [
                ("Générer votre jeton JWT IDhall", "Dans IDhall, ouvrez Mon compte > Connexion et sécurité > Jetons d'authentification pour l'API REST puis copiez votre jeton personnel."),
                ("Configurer mcpServers.idhall", "Ajoutez MCPIdhall via uvx (stdio) en local ou via l'URL Streamable HTTP sur un serveur d'équipe."),
                ("Redémarrer Claude et tester", "Redémarrez Claude Desktop (ou rechargez Claude Code) puis demandez : « Appelle idhall_whoami pour vérifier mon compte IDhall. »"),
            ],
            "local_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "command": "uvx",\n      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],\n      "env": {\n        "IDHALL_API_TOKEN": "<votre_jeton_jwt_idhall>"\n      }\n    }\n  }\n}',
            "remote_snippet": 'claude mcp add --transport http idhall https://mcp-idhall.votre-domaine.fr/mcp \\\n  --header "Authorization: Bearer <votre_jeton_jwt_idhall>"',
        },
    },
    {
        "slug": "cursor-vscode",
        "en": {
            "nav": "Cursor & VS Code",
            "title": "Connect Cursor, Windsurf & VS Code Copilot to IDhall — MCPIdhall",
            "meta": "Configure MCPIdhall in Cursor (.cursor/mcp.json), Windsurf, and VS Code GitHub Copilot (.vscode/mcp.json) for full IDhall REST API v1 access.",
            "h1": "Connect Cursor, Windsurf & VS Code to IDhall",
            "lead": "Bring all 34 typed IDhall MCP tools and 208 API endpoints directly into your IDE with strict per-user JWT RBAC.",
            "config_path": "Cursor: `~/.cursor/mcp.json` or `.cursor/mcp.json` · VS Code: `.vscode/mcp.json`",
            "steps": [
                ("Create a personal IDhall JWT", "Generate a scoped token in IDhall > My Account > Login & Security > REST API authentication tokens."),
                ("Add the MCP server config", "Place the stdio (uvx) or remote streamable-http block inside your IDE's mcp.json file."),
                ("Enable tools & test", "Refresh MCP servers in Cursor/VS Code settings and test with idhall_about and idhall_list_reference_items."),
            ],
            "local_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "command": "uvx",\n      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],\n      "env": {\n        "IDHALL_API_TOKEN": "<your_idhall_jwt_token>"\n      }\n    }\n  }\n}',
            "remote_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "url": "https://mcp-idhall.your-domain.com/mcp",\n      "headers": {\n        "Authorization": "Bearer <your_idhall_jwt_token>"\n      }\n    }\n  }\n}',
        },
        "fr": {
            "nav": "Cursor & VS Code",
            "title": "Connecter Cursor, Windsurf & VS Code à IDhall — MCPIdhall",
            "meta": "Configurez MCPIdhall dans Cursor (.cursor/mcp.json), Windsurf et VS Code Copilot (.vscode/mcp.json) pour piloter l'API REST IDhall v1.",
            "h1": "Connecter Cursor, Windsurf & VS Code à IDhall",
            "lead": "Intégrez les 34 outils MCP typés et les 208 endpoints IDhall directement dans votre IDE avec un RBAC JWT strict par utilisateur.",
            "config_path": "Cursor : `~/.cursor/mcp.json` ou `.cursor/mcp.json` · VS Code : `.vscode/mcp.json`",
            "steps": [
                ("Créer un jeton JWT IDhall", "Générez un jeton personnel dans IDhall > Mon compte > Connexion et sécurité > Jetons d'authentification pour l'API REST."),
                ("Ajouter la configuration MCP", "Ajoutez le bloc stdio (uvx) ou streamable-http distant dans le fichier mcp.json de votre IDE."),
                ("Activer et vérifier", "Rechargez les serveurs MCP dans les paramètres et testez avec idhall_about puis idhall_list_reference_items."),
            ],
            "local_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "command": "uvx",\n      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],\n      "env": {\n        "IDHALL_API_TOKEN": "<votre_jeton_jwt_idhall>"\n      }\n    }\n  }\n}',
            "remote_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "url": "https://mcp-idhall.votre-domaine.fr/mcp",\n      "headers": {\n        "Authorization": "Bearer <votre_jeton_jwt_idhall>"\n      }\n    }\n  }\n}',
        },
    },
    {
        "slug": "antigravity",
        "en": {
            "nav": "Google Antigravity",
            "title": "Connect Google Antigravity to IDhall (+ Agent Skill) — MCPIdhall",
            "meta": "Set up MCPIdhall and the canonical idhall agent skill in Google Antigravity using one-prompt auto-setup or manual ~/.gemini/config/mcp_config.json.",
            "h1": "Connect Google Antigravity to IDhall",
            "lead": "Combine MCPIdhall with the canonical `skills/idhall/` operational playbook for guided initiative creation, W6 contribution action extraction, and targeted spelling checks.",
            "config_path": "Linux/macOS: `~/.gemini/config/mcp_config.json` · Windows: `%USERPROFILE%\\.gemini\\config\\mcp_config.json`",
            "steps": [
                ("Copy the one-prompt setup", "Open docs/ANTIGRAVITY_SETUP_PROMPT.md on GitHub and paste the prompt into Antigravity — choose remote HTTPS or local stdio."),
                ("Install the idhall agent skill", "The prompt (or cp -r skills/idhall ~/.gemini/config/skills/) installs SKILL.md and all 4 reference guides."),
                ("Add your JWT locally & verify", "Paste your personal IDhall JWT directly into your local mcp_config.json (never in chat), reload MCP servers, and run idhall_whoami."),
            ],
            "local_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "command": "uvx",\n      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],\n      "env": {\n        "IDHALL_API_TOKEN": "<your_idhall_jwt_token>"\n      }\n    }\n  }\n}',
            "remote_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "url": "https://mcp-idhall.your-domain.com/mcp",\n      "headers": {\n        "Authorization": "Bearer <your_idhall_jwt_token>"\n      }\n    }\n  }\n}',
        },
        "fr": {
            "nav": "Google Antigravity",
            "title": "Connecter Google Antigravity à IDhall (+ Skill Agent) — MCPIdhall",
            "meta": "Installez MCPIdhall et la skill officielle idhall dans Google Antigravity en 1 prompt ou via ~/.gemini/config/mcp_config.json.",
            "h1": "Connecter Google Antigravity à IDhall",
            "lead": "Associez MCPIdhall à la skill canonique `skills/idhall/` pour bénéficier de la création guidée, de l'extraction d'actions W6 et de la confirmation orthographique ciblée.",
            "config_path": "Linux/macOS : `~/.gemini/config/mcp_config.json` · Windows : `%USERPROFILE%\\.gemini\\config\\mcp_config.json`",
            "steps": [
                ("Copier le prompt d'installation", "Ouvrez docs/ANTIGRAVITY_SETUP_PROMPT.md sur GitHub et collez la version française dans Antigravity (mode distant HTTPS ou local stdio)."),
                ("Installer la skill agent idhall", "Le prompt (ou cp -r skills/idhall ~/.gemini/config/skills/) installe SKILL.md et ses 4 fichiers de référence."),
                ("Renseigner le jeton en local et tester", "Collez votre jeton JWT IDhall dans votre mcp_config.json local (jamais dans le chat), rechargez MCP et lancez idhall_whoami."),
            ],
            "local_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "command": "uvx",\n      "args": ["--from", "git+https://github.com/smilebob/MCPIdhall", "mcp-idhall"],\n      "env": {\n        "IDHALL_API_TOKEN": "<votre_jeton_jwt_idhall>"\n      }\n    }\n  }\n}',
            "remote_snippet": '{\n  "mcpServers": {\n    "idhall": {\n      "url": "https://mcp-idhall.votre-domaine.fr/mcp",\n      "headers": {\n        "Authorization": "Bearer <votre_jeton_jwt_idhall>"\n      }\n    }\n  }\n}',
        },
    },
]

FAQ_ITEMS: dict[str, list[tuple[str, str]]] = {
    "en": [
        (
            "Is there an OpenAPI 3.1.0 / Swagger specification for the IDhall REST API v1?",
            "Yes. MCPIdhall publishes a validated OpenAPI 3.1.0 specification covering all 208 endpoints (128 paths and 125 typed schemas) generated from IDhall's introspection API. Browse it interactively in the API Explorer or download openapi.json directly for Postman, Bruno, or Swagger UI.",
        ),
        (
            "How do I connect Claude Desktop, Cursor, or Antigravity to IDhall (Humanperf)?",
            "Generate a personal JWT token in IDhall (My Account > Login & Security > REST API authentication tokens), then add MCPIdhall via uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall (local stdio) or via the team HTTPS endpoint (/mcp) with your Authorization: Bearer header.",
        ),
        (
            "How do I install MCPIdhall with uvx without cloning the repo?",
            "Run uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall (zero clone directly from GitHub), or clone https://github.com/smilebob/MCPIdhall and run uv sync. Both methods bundle the local 208-endpoint catalog for instant offline lookup.",
        ),
        (
            "Does MCPIdhall store any shared credentials or bypass IDhall RBAC?",
            "No. In multi-user HTTP mode, every request supplies its own IDhall JWT token in the Authorization header, and the server never falls back to an environment token unless explicitly overridden. All actions strictly respect each user's IDhall access profile.",
        ),
        (
            "Can I run MCPIdhall in strict read-only mode?",
            "Yes. Set IDHALL_READ_ONLY=true on the server to block all POST, PUT, PATCH, and DELETE operations (including file uploads) with HTTP 403 at the server boundary.",
        ),
        (
            "How do I deploy MCPIdhall with Docker, Portainer, or Nginx Proxy Manager?",
            "Pull the hardened non-root multi-arch image ghcr.io/smilebob/mcpidhall:latest (linux/amd64 and linux/arm64, signed with SLSA provenance and SPDX SBOM). Follow our Docker & Portainer Guide for secure 127.0.0.1 binding behind Nginx Proxy Manager.",
        ),
        (
            "Does MCPIdhall work with on-premise IDhall instances?",
            "Yes. By default, SSRF protection restricts outbound HTTPS calls to *.idhall.com on port 443 and blocks private IPs. For internal deployments, set IDHALL_ALLOWED_HOSTS (and IDHALL_BASE_URL) plus IDHALL_ALLOW_PRIVATE_NETWORKS=true.",
        ),
        (
            "Does MCPIdhall support binary file attachments?",
            "Yes. The idhall_upload_resource tool performs RFC 7578 multipart/form-data uploads on 6 targets: idea, opportunity-analysis, action-plan-task, plan, event, and risk (default 25 MiB cap via IDHALL_MAX_UPLOAD_BYTES).",
        ),
        (
            "How does MCPIdhall handle IDhall rate limiting (HTTP 429)?",
            "The async HTTP client automatically applies exponential backoff on HTTP 429 (honoring Retry-After headers) and retries idempotent 502/503/504 responses while never retrying non-idempotent POST failures.",
        ),
        (
            "Is MCPIdhall an official Humanperf Software product?",
            "No. MCPIdhall is an independent, community-maintained open-source project licensed under Apache 2.0 and is not affiliated with Humanperf Software.",
        ),
    ],
    "fr": [
        (
            "Existe-t-il une spécification OpenAPI 3.1.0 / Swagger pour l'API REST IDhall v1 ?",
            "Oui. MCPIdhall publie une spécification OpenAPI 3.1.0 validée couvrant les 208 endpoints (128 chemins et 125 schémas typés) générée depuis l'introspection IDhall. Consultez-la dans l'explorateur interactif ou téléchargez openapi.json pour Postman, Bruno ou Swagger UI.",
        ),
        (
            "Comment connecter Claude Desktop, Cursor ou Antigravity à IDhall (Humanperf) ?",
            "Générez un jeton JWT personnel dans IDhall (Mon compte > Connexion et sécurité > Jetons d'authentification pour l'API REST), puis configurez MCPIdhall via uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall (stdio local) ou via l'URL HTTPS d'équipe (/mcp) avec l'en-tête Authorization: Bearer.",
        ),
        (
            "Comment installer MCPIdhall avec uvx sans cloner le dépôt ?",
            "Exécutez uvx --from git+https://github.com/smilebob/MCPIdhall mcp-idhall (sans clonage directement depuis GitHub), ou clonez https://github.com/smilebob/MCPIdhall puis lancez uv sync. Les deux modes embarquent le catalogue local des 208 endpoints.",
        ),
        (
            "MCPIdhall stocke-t-il des secrets partagés ou contourne-t-il les droits IDhall ?",
            "Non. En mode HTTP multi-utilisateurs, chaque requête transmet son propre jeton JWT IDhall dans l'en-tête Authorization ; aucune clé partagée n'est stockée côté serveur. Toutes les actions respectent strictement les permissions RBAC de chaque utilisateur.",
        ),
        (
            "Peut-on déployer MCPIdhall en lecture seule stricte ?",
            "Oui. Définissez IDHALL_READ_ONLY=true côté serveur pour bloquer toutes les opérations POST, PUT, PATCH et DELETE (y compris les téléversements de fichiers) avec une erreur HTTP 403.",
        ),
        (
            "Comment déployer MCPIdhall avec Docker, Portainer ou Nginx Proxy Manager ?",
            "Utilisez l'image multi-arch durcie et non-root ghcr.io/smilebob/mcpidhall:latest (linux/amd64 et linux/arm64, SBOM SPDX et attestation SLSA). Consultez notre guide Docker & Portainer pour une exposition sécurisée derrière Nginx Proxy Manager.",
        ),
        (
            "MCPIdhall fonctionne-t-il avec une instance IDhall on-premise ?",
            "Oui. Par défaut, la protection anti-SSRF limite les appels HTTPS sortants à *.idhall.com sur le port 443 et bloque les IP privées. Pour un déploiement interne, renseignez IDHALL_ALLOWED_HOSTS (et IDHALL_BASE_URL) ainsi que IDHALL_ALLOW_PRIVATE_NETWORKS=true.",
        ),
        (
            "MCPIdhall gère-t-il les pièces jointes binaires ?",
            "Oui. L'outil idhall_upload_resource téléverse des fichiers binaires en multipart/form-data (RFC 7578) sur 6 cibles : idea, opportunity-analysis, action-plan-task, plan, event et risk (limite de 25 Mio par défaut via IDHALL_MAX_UPLOAD_BYTES).",
        ),
        (
            "Comment MCPIdhall gère-t-il le rate limiting IDhall (HTTP 429) ?",
            "Le client HTTP asynchrone applique un backoff exponentiel automatique sur HTTP 429 (en respectant Retry-After) et ne relance que les requêtes idempotentes sur 502/503/504, jamais les POST non idempotents.",
        ),
        (
            "MCPIdhall est-il un produit officiel de Humanperf Software ?",
            "Non. MCPIdhall est un projet communautaire open-source indépendant sous licence Apache 2.0, non affilié à Humanperf Software.",
        ),
    ],
}
