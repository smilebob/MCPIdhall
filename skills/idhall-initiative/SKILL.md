---
name: idhall-initiative
description: Création, publication et suivi d'initiatives dans IDHALL via le serveur MCP `idhall`. À activer systématiquement dès que l'utilisateur demande de créer, publier, modifier ou suivre une initiative IDHALL.
---

# Skill — Gestion des initiatives IDHALL

Cette skill encadre la création, la publication et le suivi d'initiatives dans **IDHALL** (Humanperf Software) via les outils du serveur MCP `idhall`. Elle est conçue pour fonctionner de manière générique sur n'importe quelle instance IDHALL.

---

## 1. Découverte dynamique du contexte (avant toute création)

Ne jamais coder en dur d'identifiants d'utilisateur, d'axe, d'organisation ou de catégorie. Avant de créer une initiative, interroger l'instance IDHALL courante :

1. **Utilisateur courant :** appeler `idhall_whoami` pour récupérer l'`id` et le nom de l'utilisateur authentifié.
2. **Axes (`plans`) :** appeler `idhall_list_reference_items(resource="plans")`.
3. **Champs requis sur l'axe choisi :** appeler `idhall_get_idea_input_availability(plan_id=<plan_id>)` afin d'identifier les champs obligatoires (ex. `targeted_organizations`, `targeted_sites`, etc.).
4. **Référentiels utiles :** appeler `idhall_list_reference_items` pour `organizations`, `categories`, etc., selon les besoins de l'axe.

---

## 2. Collecte systématique avant création

Demander systématiquement les éléments suivants s'ils ne figurent pas déjà dans la demande de l'utilisateur :

1. **Publication ou brouillon :** demander explicitement s'il faut **publier l'initiative immédiatement** ou la créer en **brouillon**.
2. **Approbateur (`submission_options.approver`) :** demander systématiquement **qui désigner comme approbateur** (l'utilisateur courant retourné par `idhall_whoami`, ou un autre utilisateur issu de `idhall_list_users`).
   - *Règle :* dès lors que l'approbateur est l'**utilisateur courant** (et sauf demande explicite de brouillon), publier directement l'initiative via `idhall_create_idea` avec `submission_options: {"approver": <current_user_id>}`.
   - *Important :* ne **jamais** déclencher d'approbation automatique (`approve--launch-implementation`) sans demande explicite de l'utilisateur.
3. **Dates de début et de fin (`implementation_timerange`) :** demander systématiquement la **date de début** et la **date de fin estimée** (`YYYY-MM-DD`) afin de les renseigner dès la création dans `extra_fields.implementation_timerange`.
4. **Axe (`plan`), services concernés (`targeted_organizations`) et catégorie (`category`) :** proposer les valeurs issues de l'instance IDHALL.
5. **Rôles et contacts métier :**
   - Renseigner `sponsor` et `implementation_coordinator` si précisés.
   - Si un point de contact métier n'a **pas de compte utilisateur IDHALL** (vérifiable via `idhall_list_users`), le mentionner explicitement dans `description` (ex. `Point de contact métier : Prénom Nom (Service)`).
6. **Plan d'action initial :** proposer de créer les premières tâches via `idhall_create_action_plan_task`.

---

## 3. Structure d'appel API à la création

### Publication directe (`idhall_create_idea`)
```json
{
  "plan": "<plan_id>",
  "title": "Intitulé clair (max 150 caractères)",
  "context": "Constat terrain et problématique...",
  "description": "Action envisagée...\n\nPoint de contact métier : ...",
  "extra_fields": {
    "targeted_organizations": ["<org_id>"],
    "category": "<category_id>",
    "benefits": "Résultats attendus...",
    "sponsor": "<user_id>",
    "implementation_coordinator": "<user_id>",
    "implementation_timerange": {
      "start": "YYYY-MM-DD",
      "end": "YYYY-MM-DD"
    },
    "submission_options": {
      "approver": "<approver_user_id>"
    }
  }
}
```

### Création en brouillon (`idhall_create_idea_draft`)
À utiliser uniquement si l'utilisateur choisit explicitement de ne pas publier tout de suite.

---

## 4. Suivi et mise à jour d'une initiative existante

- **Modifier les champs** (description, résultats attendus, etc.) : `idhall_update_idea`.
- **Tracer un échange** (mail envoyé, réunion, décision intermédiaire) : `idhall_add_idea_contribution`.
- **Mettre à jour l'avancement d'une tâche** : `idhall_update_task_progress` (`percent`, `comment`).
  - *Attention :* IDHALL n'autorise la mise à jour du `%` d'avancement d'une tâche que lorsque l'initiative est au stade *« en cours de mise en œuvre »* (sinon l'API renvoie HTTP 405).
