# IDhall Workflow Runbooks

Detailed step-by-step operational procedures for all 8 IDhall workflows. Always follow the Core Operating Rules and Confirmation Guardrails in `SKILL.md`.

---

## Workflow 1: Guided Initiative Creation

Use when the user wants to capture a new idea, irritant, field need, or improvement initiative.

1. **Resolve caller identity & available plans:**
   * Call `idhall_whoami` (if not already cached in session) to obtain `current_user_id`.
   * Call `idhall_list_reference_items(resource="plans", props=["id", "title"])`.
2. **Check plan requirements & submission guidance:**
   * Once the target `plan_id` is known (or inferred when only 1–3 plans exist), call `idhall_get_idea_input_availability(plan_id=<plan_id>)` to identify all `required: true` fields and ignore `available: false` fields.
   * Optionally check `idhall_list_reference_items(resource="idea-submission-guidances")` if the user asks how to structure the declaration.
3. **Collect all missing key decisions in ONE concise grouped prompt** (or one-by-one if `/grill-me` is active):
   * **Publish vs Draft:** Should the initiative be published now (`idhall_create_idea`) or created as a draft (`idhall_create_idea_draft`)?
   * **Approver (`submission_options.approver`):** Who should approve it? (Default recommendation: current user from `idhall_whoami`, or another user from `idhall_list_users`).
   * **Planned dates (`implementation_timerange`):** Start date and estimated end date (`YYYY-MM-DD`).
   * **Plan & mandatory fields:** Target `plan`, all `required: true` fields (e.g., `targeted_organizations`, `targeted_sites`), and optional `category` / `classes` / `sponsor` / `implementation_coordinator`.
   * **Initial action plan:** Whether to create initial tasks right after creation.
4. **Resolve all referenced IDs (never guess):**
   * Look up organizations, sites, categories, processes, risks, etc. via `idhall_list_reference_items`.
   * Look up users via `idhall_list_users`. If a named business contact has **no IDhall account**, include them clearly in `description` (e.g., `Business contact: First Last (Scope)`).
5. **Create according to the Publication Rule:**
   * **Publish (`idhall_create_idea`):** Used when the user requests publication, OR when the designated approver is the **current user** and the user did not ask for a draft.
     * Pass `title` (max 150 chars), `plan`, `context` (field problem first), `description` (action + any external contact), and `extra_fields` containing:
       * `benefits` (expected measurable results)
       * all required scope fields (e.g., `targeted_organizations`)
       * `category`, `sponsor`, `implementation_coordinator` (if specified)
       * `implementation_timerange: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}` (when provided)
       * `submission_options: {"approver": <approver_id>}` (when specified)
   * **Draft (`idhall_create_idea_draft`):** Used whenever the user explicitly chooses a draft (or wants to stage an initiative before submitting to another approver).
   * **NEVER auto-approve:** Do not call `approve--launch-implementation` unless the user explicitly asks to approve and launch implementation.
6. **Verify & follow up:**
   * Check `idhall_get_idea_stage(idea_id=<id>)` if needed to confirm the live workflow status (e.g., `SUBMITTED` vs `DRAFT`).
   * Create initial tasks via `idhall_create_action_plan_task` if requested.
   * Present a concise summary with `#id`, direct URL (`<base_url>/ideas/<id>`), workflow status, roles, dates, and created task IDs.

---

## Workflow 2: Portfolio Cockpit & Management Reporting

Use for *"my initiatives"*, *"approval queue"*, *"overdue items"*, *"portfolio review"*, or management dashboards.

1. **Resolve caller ID:** `idhall_whoami` → `UID`.
2. **Fetch active initiatives in batches (`page_size: 100`, `count: true`):**
   * In charge: `filter: {"archived": false, "person_in_charge": UID}`
   * Approval queue (when requested): `filter: {"archived": false, "approver": UID}`
   * Requested `props`: `["id", "reference", "title", "plan", "current_stage", "person_in_charge", "approver", "implementation_coordinator", "implementation_start", "implementation_end", "implementation_priority", "implementation_progress_value", "implementation_progress_confidence", "update_time"]`
   * Paginate (`offset: 100, 200, ...`) if `total_count > 100`.
3. **Filter out terminal statuses** (`CLOSED_WITH_SUCCESS`, `CLOSED_WITHOUT_SUCCESS`, `REJECTED`) unless historical reporting was requested.
4. **Classify into 5 actionable buckets** (comparing `implementation_end` with today's date):
   * **Priority 1 — Awaiting Decision / Action:** `current_stage.status` in `SUBMITTED`, `APPROVER_CHANGED`, `DETAILS_REQUESTED`, `EXPERTISE_REQUESTED`, `ASSESSED_BY_EXPERT`.
   * **Priority 2 — Ready to Complete / Close:** `IMPLEMENTED_WITH_SUCCESS` (ready for effectiveness audit / `close`) OR `APPROVED` with `implementation_progress_value == 100` (ready for `end-implementation`).
   * **Priority 3 — Imminent Deadlines:** `APPROVED`, `< 100%`, `implementation_end` within the next 60 days (flag `VERY_LOW`/`LOW` confidence).
   * **Priority 4 — Overdue Items:** `APPROVED`, `< 100%`, `implementation_end < today` (distinguish near-complete `>= 80%` from stalled `0%`).
   * **Priority 5 — Standby & Future Horizon:** `PUT_ON_HOLD` (with `due_date`) or `implementation_end` beyond 60 days (or undated).
5. **Present the report:**
   * Compact KPI summary table (total active, awaiting decision, in progress, overdue, average progress).
   * Concise Markdown tables per bucket (`ID`, `Status`, `Due Date`, `Progress`, `Confidence`, `Title`).
   * Close with 2–3 concrete next-step proposals.

---

## Workflow 3: Instruction, Expertise & Opportunity Analysis

Use when evaluating, clarifying, or prioritizing initiatives before decision.

1. **Inspect initiative context & current analysis:**
   * `idhall_get_idea(idea_id=<id>, props=["id", "title", "context", "description", "benefits", "current_stage", "approver", "person_in_charge"])`
   * `idhall_get_opportunity_analysis(idea_id=<id>)`
2. **Instruction transitions (when needed):**
   * Ask submitter for clarification: `idhall_transition_idea_stage(idea_id, action="request-details", payload={"comment": "...", "due_date": "YYYY-MM-DD"})`.
   * Request specialist review: `idhall_transition_idea_stage(idea_id, action="request-expertise", payload={"addressee": <expert_user_id>, "comment": "...", "due_date": "YYYY-MM-DD"})`.
   * Transfer to another approver: `idhall_transition_idea_stage(idea_id, action="change-approver", payload={"addressee": <new_approver_id>, "comment": "..."})`.
   * Put on hold: `idhall_transition_idea_stage(idea_id, action="standby", payload={"due_date": "YYYY-MM-DD", "comment": "..."})`.
3. **Create or update Opportunity Analysis (Benefits vs Achievability):**
   * Look up evaluation scales/units if needed: `idhall_list_reference_items(resource="eval-scales")` and `idhall_list_reference_items(resource="eval-units")`.
   * Inspect exact schema via `idhall_get_endpoint_spec("PUT__ideas__(id)__opportunity-analysis")` (or `PATCH__ideas__(id)__opportunity-analysis`).
   * Execute via `idhall_api_request` setting `benefits_rating` and `achievability_rating` (`VERY_LOW`, `LOW`, `AVERAGE`, `GOOD`, `EXCELLENT`, `AUTO`), measures, and `comment`.

---

## Workflow 4: Workflow Stage Transitions

Use whenever advancing, putting on hold, approving, rejecting, ending implementation, closing, or cancelling a stage.

1. **Inspect current stage:** `idhall_get_idea_stage(idea_id=<id>, props=["status", "addressee", "due_date"])`.
2. **Verify payload schema** from [API Cheatsheet](./references/api_cheatsheet.md) or `idhall_get_endpoint_spec("POST__ideas__(id)__stages__<action>")`.
   * For `reject`, fetch valid reasons from `idhall_list_reference_items(resource="idea-rejection-reasons")` if desired.
   * For `approve--launch-implementation`, ensure `implementation_coordinator` and `time_range` (`start`, `end`) are provided (plus optional `priority`: `HIGH` | `NORMAL` | `LOW`).
3. **Apply confirmation guardrails:** Require explicit user confirmation before `reject`, `close`, `cancel`, `approve--launch-implementation`, `approve--end-implementation`, or batch transitions (`> 1` initiative).
4. **Execute:** `idhall_transition_idea_stage(idea_id=<id>, action="<action>", payload={...})`.
5. **Report outcome:** Display returned `status`, `addressee`, and `due_date`.

---

## Workflow 5: Structured Action Plan & Implementation Tracking

Use when organizing execution (phases, sections/lots, tasks) or updating progress.

1. **Inspect implementation & action plan:**
   * `idhall_get_idea_implementation(idea_id=<id>, props=["implementation_coordinator", "time_range", "priority", "progress"])`
   * `idhall_list_action_plan_tasks(idea_id=<id>, props=["id", "title", "owner", "progress", "time_range", "phase", "section"])`
2. **Optional structuring (for multi-step / DMAIC / rollout projects):**
   * **Phase Template:** List templates with `idhall_list_reference_items(resource="phases-templates")`, then attach via `idhall_api_request("PUT", "/api/v1/ideas/{id}/action-plan/phase-template", json_body={"phases_template": <template_id>})`.
   * **Sections (Lots):** Create workstreams via `idhall_api_request("POST", "/api/v1/ideas/{id}/action-plan/sections", json_body={"title": "..."})`.
   * **Action Plan Templates:** Inspect reusable templates with `idhall_list_reference_items(resource="action-plan-templates")`.
3. **Manage tasks:**
   * Create: `idhall_create_action_plan_task(idea_id, title, owner?, description?, phase?, section?, time_range?)`.
   * Update metadata: `idhall_update_action_plan_task(idea_id, task_id, fields={...})`.
   * Adjust implementation dates/coordinator/priority: `idhall_api_request("PATCH", "/api/v1/ideas/{id}/implementation", json_body={...})`.
   * Delete: **confirm first**, then `idhall_delete_action_plan_task(idea_id, task_id)`.
4. **Update progress & confidence:**
   * Task progress: `idhall_update_task_progress(idea_id, task_id, percent?, confidence?, comment?)`.
   * Overall initiative progress: `idhall_update_idea_implementation_progress(idea_id, percent?, confidence?, comment?)`.
   * *Note:* `confidence` accepts `VERY_LOW`, `LOW`, `MEDIUM`, `HIGH`, `VERY_HIGH`. If the initiative is not in `APPROVED` (in implementation), IDhall returns `HTTP 405` — inform the user clearly so they can decide whether to transition the initiative first.

---

## Workflow 6: Collaboration, Resources & Knowledge Capture

Use when logging an email, meeting, decision note, link, or tag on an initiative.

1. **Contributions (activity feed / audit trail):**
   * Read: `idhall_list_idea_contributions(idea_id=<id>, props=["id", "author", "creation_time", "text", "sentiment"])`.
   * Add: `idhall_add_idea_contribution(idea_id=<id>, text="...", sentiment?)` (`UNFAVORABLE`, `NOT_VERY_FAVORABLE`, `MIXED`, `FAVORABLE`, `VERY_FAVORABLE`).
2. **Memo & Tags:**
   * Memo: `idhall_get_idea_memo` / `idhall_set_idea_memo(idea_id, memo)`.
   * Tags: `idhall_get_idea_tags` / `idhall_manage_idea_tags(idea_id, operation="add"|"replace"|"remove", tags=[...])`.
3. **Resources (external URLs, cross-initiative links, files):**
   * Attach URL or cross-initiative link to `context`, `description`, or `benefits` via `idhall_api_request("POST", "/api/v1/ideas/{id}/resources", query_params={"field": "description"}, json_body={"url": "...", "title": "...", "description": "..."})` (or `{"idea": <other_idea_id>, "title": "..."}`). Always inspect `POST__ideas__(id)__resources` first if uploading files.

---

## Workflow 7: Effectiveness Verification (`audits`) & Closure

Use when an initiative's implementation is finished and results must be verified before formal closure.

1. **End implementation (if still `APPROVED`):**
   * Confirm with user, then execute `idhall_transition_idea_stage(idea_id, action="end-implementation", payload={"status": "IMPLEMENTED_WITH_SUCCESS" | "IMPLEMENTED_WITHOUT_SUCCESS", "comment": "..."})`.
2. **Record post-implementation effectiveness verification (`audits`):**
   * List existing audits: `idhall_api_request("GET", "/api/v1/ideas/{id}/audits", query_params={"props": ["id", "author", "creation_time", "text", "sentiment"]})`.
   * Add audit: `idhall_api_request("POST", "/api/v1/ideas/{id}/audits", json_body={"text": "...", "sentiment": "POSITIVE"})` (`VERY_NEGATIVE`, `NEGATIVE`, `MIXED`, `POSITIVE`, `VERY_POSITIVE`).
3. **Formal closure (`close`):**
   * Require explicit confirmation, then call `idhall_transition_idea_stage(idea_id, action="close", payload={"status": "CLOSED_WITH_SUCCESS" | "CLOSED_WITHOUT_SUCCESS", "comment": "..."})`.

---

## Workflow 8: Universal Access to All 208 Endpoints & GRC Ecosystem

Use for specialized domains not covered by the 32 dedicated tools (e.g., `risks`, `events`, `stakeholders/{id}/contacts`, `plans` CRUD, `idea-selections`, `action-plan/sections`, `audits`, `user-registration-requests`).

1. **Search locally (0 API calls):** `idhall_search_endpoints(query="<keywords>", method="GET"|"POST"|"PATCH"|"PUT"|"DELETE")`.
2. **Inspect exact schema locally (0 API calls):** `idhall_get_endpoint_spec(endpoint_id="<id_from_step_1>")`.
   * Verify `path_params`, `request_query_params`, `request_payload_formats`, and `classes`.
3. **Apply confirmation guardrails** if mutating or destructive.
4. **Execute:** `idhall_api_request(method=..., path="/api/v1/...", query_params=..., json_body=...)`.
