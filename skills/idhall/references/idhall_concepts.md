# IDhall Functional Model, Lifecycle & Terminology

Understanding how **IDhall** (*Humanperf Software*) is designed ensures AI agents use the right object, role, and workflow transition for every business situation instead of forcing everything into free text.

---

## 1. Platform Purpose & Hierarchy

IDhall is a collaborative **"CRM of ideas and continuous improvement"** supporting participatory innovation, operational irritant tracking, Lean / Six Sigma (DMAIC / PDCA) projects, and action-plan portfolios.

```mermaid
flowchart TD
    P["Perspectives (Strategic themes)"] --> PL["Plans / Axes (Programs, campaigns, portfolios)"]
    PL --> G["Submission Guidances (Aides à la déclaration)"]
    PL --> I["Initiatives / Ideas (Core work item)"]
    I --> OA["Opportunity Analysis (Benefits vs Achievability)"]
    I --> WF["Workflow Stages (13 statuses, 10 transitions)"]
    I --> AP["Action Plan (Phase Template -> Sections / Lots -> Tasks)"]
    I --> COL["Collaboration (Contributions, Memo, Tags, Resources)"]
    I --> AUD["Effectiveness Verifications (Audits post-implementation)"]
    I -.-> GRC["GRC & Scope Links (Sites, Orgs, Processes, Products, Risks, Events, Stakeholders)"]
```

---

## 2. Role Matrix

IDhall distinguishes clear accountability roles across the lifecycle:

| API Field | French UI Label | Responsibility |
| :--- | :--- | :--- |
| `author` | Auteur / Interlocuteur principal | Primary submitter / business requester of the initiative. |
| `authors` | Co-auteurs | Additional co-submitters (up to plan limit). |
| `editor` | Rédacteur | User who drafted/entered the initiative on behalf of the author. |
| `approver` | Approbateur | Decision-maker responsible for evaluating, requesting expertise/details, approving, putting on hold, or rejecting. |
| `person_in_charge` | Responsable en cours | Dynamic owner of the *current* workflow step (approver during review, expert during expertise, coordinator during implementation, etc.). |
| `sponsor` | Sponsor | Management sponsor supporting the initiative. |
| `implementation_coordinator` | Chargé de mise en œuvre | Operational owner responsible for executing the approved initiative and its action plan. |
| `additional_members` | Membres additionnels | Team members associated with the initiative. |
| `task.owner` | Responsable de tâche | User accountable for a specific task in the action plan. |

> **External / Non-IDhall Business Contacts:** If a key business contact (client, field manager, vendor) does not have an IDhall user account (verify via `idhall_list_users`), never invent a user ID. Document them explicitly in `description` (e.g., `Business contact: First Last (Scope)`) and, when relevant on the instance, link them via `stakeholders` / stakeholder contacts.

---

## 3. Complete Initiative Lifecycle (13 Verified Statuses)

```mermaid
stateDiagram-v2
    [*] --> DRAFT : create_idea_draft
    [*] --> SUBMITTED : create_idea (published)
    DRAFT --> SUBMITTED : publish (approver)

    SUBMITTED --> DETAILS_REQUESTED : request-details
    DETAILS_REQUESTED --> SUBMITTED : details provided
    SUBMITTED --> EXPERTISE_REQUESTED : request-expertise
    EXPERTISE_REQUESTED --> ASSESSED_BY_EXPERT : expertise provided
    SUBMITTED --> APPROVER_CHANGED : change-approver
    SUBMITTED --> PUT_ON_HOLD : standby (due_date)

    SUBMITTED --> REJECTED : reject (rejection_reason)
    ASSESSED_BY_EXPERT --> APPROVED : approve--launch-implementation
    APPROVER_CHANGED --> APPROVED : approve--launch-implementation
    SUBMITTED --> APPROVED : approve--launch-implementation / approve--request-implementation-schedule
    SUBMITTED --> IMPLEMENTED_WITH_SUCCESS : approve--end-implementation

    APPROVED --> IMPLEMENTED_WITH_SUCCESS : end-implementation
    APPROVED --> IMPLEMENTED_WITHOUT_SUCCESS : end-implementation

    IMPLEMENTED_WITH_SUCCESS --> CLOSED_WITH_SUCCESS : close (after audits)
    IMPLEMENTED_WITHOUT_SUCCESS --> CLOSED_WITHOUT_SUCCESS : close
```

### Lifecycle Phases & What Is Allowed in Each Phase

1. **Capture (`DRAFT` → `SUBMITTED`)**
   * Start from the concrete field problem/irritant (`context`), then the proposed action (`description`), then measurable expected outcomes (`benefits`).
   * Check `idea-submission-guidances` if the plan provides declaration guidance.
   * Populate `implementation_timerange` (`start`, `end`) and `submission_options.approver` at creation whenever known.
2. **Instruction & Prioritization (`SUBMITTED`, `DETAILS_REQUESTED`, `EXPERTISE_REQUESTED`, `ASSESSED_BY_EXPERT`, `APPROVER_CHANGED`, `PUT_ON_HOLD`)**
   * Mature the initiative collaboratively via `contributions`, `request-details`, or `request-expertise`.
   * Quantify value vs effort using **Opportunity Analysis** (`opportunity-analysis`: `benefits_scale` / `benefits_measures` / `benefits_rating` vs `achievability_scale` / `achievability_measures` / `achievability_rating`) to position initiatives on a Gains/Effort prioritization matrix.
3. **Decision (`APPROVED` or `REJECTED`)**
   * Three approval paths:
     * `approve--launch-implementation`: immediately starts implementation with `implementation_coordinator`, `time_range`, and optional `priority`.
     * `approve--request-implementation-schedule`: approves and delegates scheduling to an `addressee`.
     * `approve--end-implementation`: approves an initiative that has already been carried out in the field.
   * Rejection (`reject`) captures a structured `rejection_reason` (from `idea-rejection-reasons`) and explanatory `comment`.
4. **Implementation & Action Plan (`APPROVED`)**
   * Only in this stage does IDhall allow updating progress (`%` and `confidence`) on implementation or tasks (otherwise the API returns `HTTP 405`).
   * Structure execution cleanly using:
     * **Phase Templates** (`phases-templates` → `action-plan/phase-template`, e.g., DMAIC, PDCA, milestone gates).
     * **Sections / Lots** (`action-plan/sections`) to group workstreams.
     * **Tasks** (`action-plan/tasks`) with `owner`, `time_range`, `phase`, `section`, `description`, and attached `resources`.
     * **Action Plan Templates** (`action-plan-templates`) for repeatable operational rollouts.
5. **Completion, Effectiveness Verification & Closure (`IMPLEMENTED_*` → `CLOSED_*`)**
   * When execution finishes, call `end-implementation` (`IMPLEMENTED_WITH_SUCCESS` or `IMPLEMENTED_WITHOUT_SUCCESS`).
   * Before final closure, IDhall supports **Effectiveness Verifications (`audits`)** (`GET/POST /ideas/{id}/audits` with `text` + `sentiment`) to confirm that expected benefits truly materialized over time.
   * Formally conclude with `close` (`CLOSED_WITH_SUCCESS` or `CLOSED_WITHOUT_SUCCESS`).
   * Use `cancel` (`DELETE /ideas/{id}/stages/current`) only to undo an erroneous last stage transition.

---

## 4. Cross-Cutting GRC, Quality & Knowledge Scope

IDhall links initiatives to enterprise governance catalogs:

* **Perimeter:** `sites`, `organizations` (services/departments), `processes`, `products`, `categories`, `classes` (typologies).
* **GRC & Quality Triggers:** `events` / `event-types` (incidents, audits, non-conformities, customer complaints), `risks` / `risk-types`, `stakeholders` / `stakeholder-types` (with `contacts`).
* **Knowledge & Portfolio Curation:** `resources` (uploaded files, external URLs, or cross-links to other IDhall initiatives), `tags`, `memo`, `idea-selections` (curated portfolios/shortlists).

---

## 5. Official FR / EN IDhall Terminology Glossary

| French (IDhall UI) | English (API / Concept) |
| :--- | :--- |
| Perspective | Perspective |
| Axe | Plan (`plan`) |
| Aide à la déclaration | Submission guidance (`idea-submission-guidances`) |
| Initiative | Idea / Initiative (`ideas`) |
| Service | Organization (`organizations`) |
| Typologie | Class (`classes`) |
| Approbateur | Approver (`approver`) |
| Chargé de mise en œuvre | Implementation coordinator (`implementation_coordinator`) |
| Analyse d'opportunité | Opportunity analysis (`opportunity-analysis`) |
| Plan de phases | Phase template (`phases-templates` / `phase-template`) |
| Lot de tâches | Action-plan section (`sections`) |
| Évènement générateur | Triggering event (`events`) |
| Partie prenante | Stakeholder (`stakeholders`) |
| Motif de non-recevabilité | Rejection reason (`idea-rejection-reasons`) |
| Vérification d'efficacité | Effectiveness verification / Audit (`audits`) |
| Sélection d'initiatives | Idea selection / Shortlist (`idea-selections`) |
