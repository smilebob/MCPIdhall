# Fiche Architecture et Sécurité — Serveur MCP IDhall (`MCPIdhall`)

> [**English version (IT_SECURITY_BRIEF.md)**](IT_SECURITY_BRIEF.md) | **Français**

Document de synthèse destiné aux revues d'architecture, de sécurité et d'exploitation DSI.

## 1. Objet et principe général

`MCPIdhall` est une passerelle **sans état (stateless)** implémentant le protocole standard Model Context Protocol (MCP) au-dessus de l'API REST officielle **IDhall v1** (Humanperf Software).

- **Aucune base de données**, **aucun stockage local** de données métier ni de jetons.
- **Aucun compte de service partagé** : chaque utilisateur s'authentifie avec son propre jeton JWT personnel généré dans IDhall (`Mon compte > Connexion et sécurité > Jetons d'authentification pour l'API REST`).
- Les droits d'accès (lecture, création, approbation, suppression) sont intégralement appliqués par le moteur RBAC natif d'IDhall pour chaque requête.

## 2. Schéma de flux réseau

```text
[Poste utilisateur / Client IA]
        │
        │  Mode A (local) : stdio (aucun port réseau ouvert)
        │  Mode B (partagé) : HTTPS via Reverse Proxy DSI (ou HTTP sur LAN isolé)
        │                     En-tête : Authorization: Bearer <JWT personnel>
        ▼
[Conteneur MCPIdhall (non-root, FS lecture seule, sans état)]
        │
        │  HTTPS exclusif (TCP/443) — redirections 30x désactivées
        │  Liste blanche stricte d'hôtes (*.idhall.com ou IDHALL_BASE_URL)
        ▼
[API REST IDhall v1 — https://<tenant>.idhall.com/api/v1/*]
```

## 3. Matrice des flux et isolation

| Flux | Source | Destination | Protocole / Port | Contrôles appliqués |
| :--- | :--- | :--- | :--- | :--- |
| Client MCP → Serveur (mode partagé) | Poste / Reverse proxy | `MCPIdhall` | HTTP/HTTPS `8000` (configurable) | Validation `Origin` navigateur (anti-DNS-rebinding, compatible clients LAN), plafond de taille de requête (`MCP_MAX_HTTP_BODY_BYTES`). |
| Serveur → API IDhall | `MCPIdhall` | `https://<tenant>.idhall.com` | HTTPS `443` uniquement | Anti-SSRF (blocage IP privées, CGNAT `100.64.0.0/10`, loopback, metadata cloud), port 443 strict, cohérence `X-IDhall-Base-Url` / `iss`, `follow_redirects=False`. |
| Sondage santé | Orchestrateur / Proxy | `MCPIdhall` (`/health`) | HTTP `8000` | Réponse minimale JSON (`status`, `service`, `version`), sans donnée sensible. |

## 4. Garanties sécurité et traçabilité

- **Isolation multi-utilisateurs :** en mode HTTP, le serveur refuse tout repli sur une variable d'environnement `IDHALL_API_TOKEN`. Chaque requête instancie des identifiants immuables limités à son contexte d'exécution.
- **Mode pilote lecture seule :** la variable `IDHALL_READ_ONLY=true` bloque côté serveur toutes les méthodes d'écriture (`POST`, `PUT`, `PATCH`, `DELETE`) avec un code HTTP `403`.
- **Journalisation d'audit JSON (compatible SIEM) :** activée par défaut sur `stderr` (`MCP_AUDIT_LOG=true`). Chaque appel API produit une ligne JSON contenant uniquement `ts`, `event`, `user_sub` (identifiant numérique JWT), `method`, `path` normalisé, `status`, `duration_ms` et `ok`. Aucun jeton, aucun paramètre de requête et aucune donnée métier ne sont journalisés.
- **Fiabilité réseau :** les réessais automatiques sur erreur passerelle (`502`/`503`/`504`) sont limités aux méthodes idempotentes (`GET`, `PUT`) pour éviter toute création de doublon ; la taille des réponses et des téléversements est bornée.
- **Conteneur et chaîne logistique (CI/CD) :**
  - Image multi-étapes non-root (`uid 10001`), système de fichiers racine en lecture seule (`read_only: true`), `cap_drop: [ALL]`, `no-new-privileges:true`, limites mémoire/CPU/PIDs (`docker-compose.yml`).
  - Chaîne CI GitHub Actions épinglée par empreinte SHA : analyse statique sécurité (`ruff`), typage strict (`mypy`), tests unitaires et d'isolation (`pytest`), audit CVE Python (`pip-audit`), scan image conteneur bloquant sur HIGH/CRITICAL (`Trivy`), génération de **SBOM SPDX** et attestation de provenance SLSA.

## 5. Prérequis recommandés pour un déploiement DSI

1. **Chiffrement en transit :** en déploiement partagé hors réseau local de confiance, exposer `MCPIdhall` uniquement derrière un reverse proxy HTTPS (Nginx Proxy Manager, Traefik, Caddy ou WAF interne) afin de chiffrer les jetons JWT en transit et d'appliquer un rate-limit par adresse IP.
2. **Verrouillage sur le tenant entreprise :** définir `IDHALL_BASE_URL=https://<votre-tenant>.idhall.com` (sans `IDHALL_ALLOWED_HOSTS`) pour restreindre strictement tous les appels sortants à l'instance de l'entreprise.
3. **Démarrage progressif :** démarrer la phase pilote avec `IDHALL_READ_ONLY=true`, puis activer l'écriture après validation métier et collecte des journaux d'audit JSON.
