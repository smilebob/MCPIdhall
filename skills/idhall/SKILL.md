---
name: idhall
description: >-
  Guides AI agents in operating the full IDhall innovation, continuous
  improvement, Lean/DMAIC, and action-plan platform (Humanperf Software)
  through the MCPIdhall MCP server. Activate whenever the user asks to create,
  publish, inspect, prioritize, evaluate (opportunity analysis), transition,
  track (action plans, phases, sections, tasks, progress, resources), verify
  effectiveness (audits), close, or report on IDhall initiatives (ideas),
  contributions, memos, tags, users, or any of the 23 reference catalogs and
  208 IDhall REST API v1 endpoints.
---

# IDhall Operational Skill (via MCPIdhall)

Use this skill for every interaction with an **IDhall** instance (*Humanperf Software*) through the `idhall` MCP server (`idhall_*` tools). It is 100% generic and adapts dynamically to any IDhall instance, organization, and user RBAC profile.

---

## 1. Core Operating Rules

1. **Always respond in the user's language** (French, English, etc.) regardless of the language of this skill, using clear, operational business terminology (see FR/EN glossary in [IDhall Concepts](./references/idhall_concepts.md)).
2. **Never hardcode instance IDs:** Always discover users, plans, organizations, sites, categories, and mandatory fields dynamically from the live IDhall instance (`idhall_whoami`, `idhall_list_reference_items`, `idhall_list_users`, `idhall_get_idea_input_availability`).
3. **Identify the caller first:** Call `idhall_whoami` (`props: ["id", "first_name", "last_name", "site", "organization"]`) once per session to obtain the authenticated user's numeric `id` (`sub`) before setting roles or filtering by `person_in_charge`, `approver`, `author`, or `owner`.
4. **Always pass `props` on read calls:** IDhall `GET` endpoints return only minimal fields (`id`, `title`) by default. Explicitly request all properties needed for the task (see [API Cheatsheet](./references/api_cheatsheet.md)).
5. **Respect rate limits (`HTTP 429`):** Prefer server-side `filter` + `page_size: 100` over N+1 per-item loops.
6. **Never guess undocumented payloads:** For any unfamiliar endpoint, inspect its exact schema with `idhall_search_endpoints` + `idhall_get_endpoint_spec` (0 network calls — local 208-endpoint catalog) before calling `idhall_api_request`.

---

## 2. Mandatory Initiative Creation Discipline

Whenever creating a new initiative, check what the user has already provided, dynamically inspect available plans and plan-specific mandatory fields (`idhall_get_idea_input_availability(plan_id=...)`), and **ask all missing key decisions in one concise grouped prompt** (unless `/grill-me` is active, in which case ask one by one):

1. **Publish now or save as draft?** (`idhall_create_idea` vs `idhall_create_idea_draft`).
2. **Who should be set as Approver?** (`extra_fields.submission_options.approver` — current user from `idhall_whoami`, or another user from `idhall_list_users`).
   * **Publication rule:** If the designated approver is the **current user** (and the user did not request a draft), publish directly via `idhall_create_idea` with `submission_options: {"approver": <current_user_id>}`.
   * **No auto-approval:** **Never** automatically execute `approve--launch-implementation` (or any other approval transition) without an explicit user request.
3. **Desired start and end dates:** Always ask for planned start and end dates (`YYYY-MM-DD`) so `extra_fields.implementation_timerange: {"start": "...", "end": "..."}` is populated right at creation.
4. **Plan & mandatory fields:** Confirm `plan` and every `required: true` field returned by `idhall_get_idea_input_availability(plan_id=...)` (e.g., `targeted_organizations`, `targeted_sites`, `category`).
5. **Roles & external contacts:** Clarify `sponsor` / `implementation_coordinator` if relevant. If a named business contact has **no IDhall user account** (verified via `idhall_list_users`), record them explicitly in `description` (and/or link a Stakeholder contact if used on the instance).
6. **Post-creation check:** Verify the resulting stage (`idhall_get_idea_stage`) if publishing, and offer to add initial action-plan tasks (`idhall_create_action_plan_task`).

---

## 3. Write Safety & Confirmation Guardrails

`MCPIdhall` operates in **read/write** mode with the caller's live JWT RBAC permissions:

* **Always require explicit confirmation BEFORE executing:**
  * Any permanent deletion (`idhall_delete_idea`, `idhall_delete_action_plan_task`, or `DELETE` via `idhall_api_request`).
  * Any high-impact or terminal workflow transition: `reject`, `close`, `cancel`, `approve--launch-implementation`, `approve--end-implementation`, or publishing a draft (`idhall_publish_idea_draft`) when not already explicitly requested.
  * Any **bulk mutation** affecting **more than 1 initiative or task** — display exact target IDs, titles, and action before executing.
* **Low-friction execution when explicitly requested by the user:**
  * All read operations (`GET`, counts, reports, endpoint lookup).
  * Creating a draft (`idhall_create_idea_draft`), publishing when explicitly confirmed (or when current user is approver and publish was chosen), updating memos/tags/contributions, and updating a single task or initiative field/progress.

---

## 4. End-to-End Workflows (Read Reference Runbooks On Demand)

Select the appropriate runbook in [Workflow Runbooks](./references/workflows.md) based on the user's goal:

| # | Workflow | When to use |
| :-: | :--- | :--- |
| **1** | **Guided Initiative Creation** | Capturing a field need, irritant, or improvement idea into a structured draft or published initiative with dates, approver, and initial tasks. |
| **2** | **Portfolio Cockpit & Reporting** | *"My initiatives"*, approval queues, overdue items, management review KPIs, and prioritized action lists. |
| **3** | **Instruction & Opportunity Analysis** | Maturing a submitted initiative: requesting details/expertise, changing approver, standby, and scoring Benefits vs Achievability. |
| **4** | **Workflow Stage Transitions** | Executing any of the 10 stage transitions or `cancel` safely with verified payloads. |
| **5** | **Action Plan & Implementation Tracking** | Structuring phase templates (DMAIC/PDCA), sections (lots), tasks, owners, dates, progress `%`, and confidence levels. |
| **6** | **Collaboration, Resources & Knowledge** | Logging emails/meetings as contributions (with sentiment), updating memos/tags, attaching files, URLs, or linked initiatives. |
| **7** | **Effectiveness Verification & Closure** | Ending implementation, recording post-implementation effectiveness audits (`audits`), and formally closing initiatives. |
| **8** | **Universal 208-Endpoint & GRC Access** | Managing risks, triggering events, stakeholders/contacts, submission guidances, selections, or any specialized endpoint. |

---

## 5. Reference Library (Progressive Disclosure)

Load only the reference file(s) needed for the current task:

* [IDhall Concepts, Lifecycle & FR/EN Glossary](./references/idhall_concepts.md) — Platform philosophy, hierarchy, role matrix, complete 13-state workflow diagram, opportunity analysis, action plans, effectiveness audits, and GRC links.
* [Workflow Runbooks](./references/workflows.md) — Detailed step-by-step procedures and output templates for all 8 workflows.
* [IDhall REST API v1 Cheatsheet](./references/api_cheatsheet.md) — Verified properties, filters, exact enums (13 stage statuses, confidence, sentiment, ratings, priority), all transition payloads, known API pitfalls, and all 23 reference catalogs.
