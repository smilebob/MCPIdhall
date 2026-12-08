# IDhall REST API v1 Cheatsheet

Verified properties, filter keys, enums, transition payloads, and pitfalls from the 208-endpoint IDhall REST API v1 spec. **Use this directly — do not call `idhall_get_endpoint_spec` for operations covered here.**

---

## 1. API Efficiency & Pitfalls

* **Minimal default projection:** `GET` returns only `{id, title}` (or `{id, first_name, last_name}`) unless `props` is passed. Request **only** the `props` needed.
* **`pop_null_values` trap:** Default is `false` (which **omits** `null` properties — optimal for tokens). Setting `pop_null_values=true` *populates* null fields and inflates JSON responses — never set it to `true` unless explicit `null` keys are required.
* **Server-side `filter` (saves calls & tokens):**
  * Always include `"archived": false` unless archived records are requested; use `page_size: 100`.
  * `MCPIdhall` automatically sends `filter` + query params in the JSON body on `GET`.
  * **`UserFilter` uses `name`** (`{"name": "Smith", "archived": false}`), **NOT** `last_name` / `first_name` (`HTTP 400`).
  * **Catalog filters (`organizations`, `sites`, `categories`, `classes`, `plans`) use `title`** (`{"title": "...", "archived": false}`) — 1 targeted call instead of paginating 100+ items.
* **`order_by` limits:** Unsupported `order_by` fields return `HTTP 400`; for `<= 100` items, sort client-side.
* **Progress requires `APPROVED` stage (`HTTP 405`, `issue_code=2120`):** `update_task_progress` and `update_idea_implementation_progress` only succeed while the initiative is in implementation.
* **Dates at creation vs after creation:**
  * Creation (`POST /ideas` or `/ideas/draft`): `extra_fields.implementation_timerange: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}`.
  * Post-creation: `PATCH /ideas/{id}` rejects `implementation_start`/`end` (`HTTP 400`) — use `PATCH /api/v1/ideas/{id}/implementation` with `{"time_range": {"start": "...", "end": "..."}}`.
* **Workflow check:** Pass `extra_fields.submission_options: {"approver": <uid>}` on `POST /ideas`. If a transition fails with `HTTP 405` (`issue_code=2121`), check `idhall_get_idea_stage`.
* **Rate limits (`HTTP 429`):** Auto-retried with backoff; still avoid N+1 loops and use `idhall_count_ideas` for counts.
* **Errors:** RFC 7807 `application/problem+json` (`title`, `issuer`, `issue_code`, `status`).

---

## 2. Verified Filter Keys & Minimal `props`

* **`IdeaFilter` (`GET /ideas`):** `id`, `title`, `keywords`, `plan`, `author`, `editor`, `approver`, `person_in_charge`, `sponsor`, `additional_member`, `current_stage` (`{"status": "..."}`), `targeted_site`, `targeted_organization`, `targeted_process`, `targeted_product`, `category`, `class`, `risk`, `stakeholder`, `event`, `implementation` (`{"coordinator", "priority", "end_date": {"from", "to"}, "progress", "confidence"}`), `archived`, `confidential`, `followed`, `tag`, `creation_time`, `publication_time`, `update_time`.
* **`UserFilter` (`GET /users`):** `id`, `name`, `email`, `job_title`, `site`, `organization`, `manager`, `profile`, `login`, `ext_id`, `archived`.
* **`PlanFilter` (`GET /plans`):** `id`, `title`, `keywords`, `in_progress`, `awaiting_launch`, `obsolete`, `perspective`, `sponsor`, `default_approver`, `archived`.
* **Catalog filters (`organizations`, `sites`, `categories`, `classes`, `processes`, `products`, `risks`, `events`, `stakeholders`):** `id`, `title`, `keywords` (where supported), `approver`, `archived`.
* **`Idea` `props`:**
  * *Light cockpit:* `["id", "title", "current_stage", "implementation_end", "implementation_progress_value", "implementation_progress_confidence"]`
  * *Full scope:* `reference`, `plan`, `category`, `classes`, `targeted_sites`, `targeted_organizations`, `targeted_processes`, `targeted_products`, `risks`, `events`, `stakeholders`, `context`, `description`, `benefits`, `memo`, `tags`, `author`, `authors`, `editor`, `approver`, `person_in_charge`, `sponsor`, `additional_members`, `implementation_coordinator`, `implementation_priority`, `implementation_start`, `implementation_actual_end`, `implementation_running_phase`, `creation_time`, `publication_time`, `update_time`.
* **`User` `props`:** `id`, `first_name`, `last_name`, `email`, `job_title`, `site`, `organization`, `manager`, `profiles`, `archived`.

---

## 3. Verified Enums (IDhall v1)

* **13 `IdeaStage.status` values:** `DRAFT`, `SUBMITTED`, `DETAILS_REQUESTED`, `EXPERTISE_REQUESTED`, `ASSESSED_BY_EXPERT`, `APPROVER_CHANGED`, `PUT_ON_HOLD`, `APPROVED`, `REJECTED`, `IMPLEMENTED_WITH_SUCCESS`, `IMPLEMENTED_WITHOUT_SUCCESS`, `CLOSED_WITH_SUCCESS`, `CLOSED_WITHOUT_SUCCESS`.
* **Priority:** `HIGH`, `NORMAL`, `LOW`.
* **Progress `confidence`:** `VERY_LOW`, `LOW`, `MEDIUM`, `HIGH`, `VERY_HIGH`.
* **Contribution `sentiment`:** `UNFAVORABLE`, `NOT_VERY_FAVORABLE`, `MIXED`, `FAVORABLE`, `VERY_FAVORABLE`.
* **Effectiveness Audit `sentiment`:** `VERY_NEGATIVE`, `NEGATIVE`, `MIXED`, `POSITIVE`, `VERY_POSITIVE`.
* **Opportunity Analysis ratings (`benefits_rating`, `achievability_rating`):** `VERY_LOW`, `LOW`, `AVERAGE`, `GOOD`, `EXCELLENT`, `AUTO`.
* **Idea resource `field` query param (`POST /ideas/{id}/resources`):** `context`, `description`, `benefits`.

---

## 4. Verified Creation & Transition Payloads

* **`idhall_create_idea` (`POST /ideas`):** `title` (<= 150), `plan`, `context`, `description`, `extra_fields`: `benefits`, `targeted_organizations`, `category`, `sponsor`, `implementation_coordinator`, `implementation_timerange: {"start", "end"}`, `submission_options: {"approver", "comment"}`.
* **`idhall_create_idea_draft` (`POST /ideas/draft`):** `title` required; all other fields optional.
* **`idhall_publish_idea_draft` (`POST /ideas/{id}/publish`):** optional `payload`: `approver`, `comment`, `comment_resources`.

| `idhall_transition_idea_stage` action | Required `payload` | Optional `payload` | Resulting status |
| :--- | :--- | :--- | :--- |
| `request-details` | `comment` | `due_date`, `comment_resources` | `DETAILS_REQUESTED` |
| `request-expertise` | `addressee`, `comment` | `due_date`, `comment_resources` | `EXPERTISE_REQUESTED` |
| `change-approver` | `addressee`, `comment` | `comment_resources` | `APPROVER_CHANGED` |
| `standby` | `due_date`, `comment` | `comment_resources` | `PUT_ON_HOLD` |
| `approve--request-implementation-schedule` | `addressee` | `due_date`, `comment`, `comment_resources` | `APPROVED` |
| `approve--launch-implementation` | `implementation_coordinator`, `time_range: {"start", "end"}` | `priority`, `comment`, `comment_resources` | `APPROVED` |
| `approve--end-implementation` | `implementation_coordinator`, `comment` | `status` (`IMPLEMENTED_*`), `comment_resources` | `IMPLEMENTED_*` |
| `reject` | `comment` | `rejection_reason` (ID), `comment_resources` | `REJECTED` |
| `end-implementation` | `comment` | `status` (`IMPLEMENTED_*`), `comment_resources` | `IMPLEMENTED_*` |
| `close` | `comment` | `status` (`CLOSED_*`), `comment_resources` | `CLOSED_*` |
| `cancel` | *(none — `DELETE /ideas/{id}/stages/current`)* | — | Previous stage |

---

## 5. All 23 Reference Catalogs (`idhall_list_reference_items`)

`plans`, `perspectives`, `categories`, `classes`, `sites`, `organizations`, `processes`, `products`, `risks`, `risk-types`, `stakeholders`, `stakeholder-types`, `events`, `event-types`, `eval-scales`, `eval-units`, `user-profiles`, `action-plan-templates`, `phases-templates`, `idea-selections`, `idea-rejection-reasons`, `idea-submission-guidances`, `countries`.

---

## Binary Attachment Uploads (`idhall_upload_resource`)

Upload files in `multipart/form-data` (RFC 7578) via `idhall_upload_resource(target, target_id, filename, content_base64, ...)`:

| `target` | Endpoint | Mandatory extra arg |
| :--- | :--- | :--- |
| `idea` | `POST /api/v1/ideas/{target_id}/resources` | `field`: `context` \| `description` \| `benefits` |
| `opportunity-analysis` | `POST /api/v1/ideas/{target_id}/opportunity-analysis/resources` | — |
| `action-plan-task` | `POST /api/v1/ideas/{target_id}/action-plan/tasks/{task_id}/resources` | `task_id` |
| `plan` | `POST /api/v1/plans/{target_id}/resources` | — |
| `event` | `POST /api/v1/events/{target_id}/resources` | — |
| `risk` | `POST /api/v1/risks/{target_id}/resources` | — |

* Optional fields: `title` (max 255 chars), `description`, `content_type` (auto-guessed from `filename` if omitted).
* Guardrails: default max size **25 MiB** (`IDHALL_MAX_UPLOAD_BYTES`), filename path-stripped automatically, blocked (`HTTP 403`) when `IDHALL_READ_ONLY=true`.
