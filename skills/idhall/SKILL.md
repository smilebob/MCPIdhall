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

Generic, token- and API-efficient playbook for any **IDhall** instance (*Humanperf Software*) via the `idhall` MCP server.

---

## 1. Token & API Call Efficiency (Highest Priority)

Every MCP call costs both network/rate-limit budget (`HTTP 429`) and context tokens. Enforce strictly:

1. **Session-cache metadata — never re-fetch:** Call `idhall_whoami`, `plans`, `input_availability`, `categories`, or reference catalogs **at most once per session**; reuse results from conversation memory.
2. **Parallelize independent reads:** Issue independent read calls (e.g., `whoami` + `plans` + `categories`) **in the same turn** to minimize turns and context replay.
3. **Filter server-side before paginating:**
   * Always pass `archived: false` (unless archived items are requested) and `page_size: 100`.
   * Lookup by name/title in **1 call** using verified filter keys: `UserFilter` uses `{"name": "..."}` (NOT `last_name`), `OrganizationFilter`/`SiteFilter`/`CategoryFilter` use `{"title": "..."}`.
   * Use `idhall_count_ideas` instead of `idhall_list_ideas` when only counts/KPIs are needed.
4. **Minimal `props` projection (no N+1 loops):** IDhall `GET` returns only `{id, title}` by default. Request **only the exact `props` needed** in one batched `list` call — never loop `idhall_get_idea` after `idhall_list_ideas`.
5. **Skip `get_endpoint_spec` for known operations:** All standard endpoints, enums, filters, and all 10 stage transitions are already verified in [API Cheatsheet](./references/api_cheatsheet.md). Only call `idhall_search_endpoints` + `idhall_get_endpoint_spec` for specialized endpoints outside the cheatsheet (avoids loading 15–30 KB JSON specs).
6. **Single-shot writes:** Populate all known fields (`context`, `description`, `benefits`, required scope fields, `implementation_timerange`, `submission_options`) in the **single** `idhall_create_idea` / `draft` call. Do not run redundant post-creation `PATCH` or `GET` calls unless an error occurs. For bulk task setup, batch creates in parallel or use `PUT /ideas/{id}/action-plan/tasks`.
7. **Progressive reference loading:** Do **not** read all files in `references/` upfront. Read only the specific file (and section) required by the task.

---

## 2. Core Operating & Creation Rules

* **Respond in the user's language** (French, English, etc.) with direct operational terminology.
* **Never hardcode instance IDs:** Resolve user, plan, org, and category IDs dynamically from the live instance.
* **Mandatory Guided Creation (ask missing items in ONE grouped prompt, unless `/grill-me` is active):**
  1. **Publish now or save as draft?** (`idhall_create_idea` vs `idhall_create_idea_draft`).
  2. **Approver (`submission_options.approver`):** Ask who approves (current user from `whoami` or another user via `UserFilter.name`). If approver is the **current user** (and draft was not requested), publish directly via `idhall_create_idea`. **Never auto-approve** (`approve--launch-implementation`) unless explicitly requested.
  3. **Start & end dates (`implementation_timerange`):** Ask for planned `start` and `end` (`YYYY-MM-DD`) to fill at creation.
  4. **Plan & mandatory fields:** Check `idhall_get_idea_input_availability(plan_id=...)` once; only fetch reference catalogs for fields actually required or requested.
  5. **External contacts (no IDhall account):** Verify with `idhall_list_users(filter={"name": "..."})`; if absent, record explicitly in `description`.

---

## 3. Write Safety & Confirmation Guardrails

* **Require explicit confirmation BEFORE:** permanent deletions (`DELETE`), high-impact/terminal transitions (`reject`, `close`, `cancel`, `approve--*`), publishing an existing draft if not requested, or any **bulk mutation (`> 1` item)** (show target IDs + titles first).
* **No extra friction for explicit single-item actions:** reads, drafts, confirmed publication, single updates, contributions, memos, tags, and single progress updates.

---

## 4. Reference Routing (Load Only What Is Needed)

| Need | Read this reference |
| :--- | :--- |
| **Exact filters, enums, transition payloads, API pitfalls** *(load first for API calls)* | [API Cheatsheet](./references/api_cheatsheet.md) |
| **Step-by-step runbooks (8 workflows — read only the needed section)** | [Workflow Runbooks](./references/workflows.md) |
| **IDhall methodology, 13-state diagram, roles, GRC, FR/EN glossary** *(only if modeling/explaining IDhall)* | [IDhall Concepts](./references/idhall_concepts.md) |
