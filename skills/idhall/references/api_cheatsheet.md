# IDhall REST API v1 Cheatsheet

Verified reference of properties, enums, filter keys, workflow transition payloads, and known behaviors from the official IDhall REST API v1 catalog (208 endpoints).

---

## 1. Known API Behaviors & Pitfalls

* **Minimal default projection:** `GET` endpoints return only `{id, title}` (or `{id, first_name, last_name}` for users) unless `props` is explicitly passed.
* **Structured `filter` on `GET`:** Handled automatically by `MCPIdhall` (sends all query params in the JSON body when `filter` is present, since IDhall reads either the query string OR the JSON body, never both).
* **`order_by` limitations:** Not all properties are valid `order_by` keys (e.g., `order_by=creation_time` on `/users` returns `HTTP 400`). For small collections (`<= 100`), fetch with `page_size: 100` and sort client-side.
* **Progress updates require `APPROVED` stage (`HTTP 405`):** Calling `idhall_update_task_progress` or `idhall_update_idea_implementation_progress` before the initiative is in implementation returns `HTTP 405` (`issue_code=2120`).
* **Draft vs Live verification:** Always pass `extra_fields.submission_options: {"approver": <user_id>}` when publishing with a known approver, and check `idhall_get_idea_stage` if workflow transitions return `HTTP 405` (`issue_code=2121`: not awaiting decision).
* **Dates at creation vs after creation:**
  * At creation (`POST /ideas` or `POST /ideas/draft`): pass `extra_fields.implementation_timerange: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}`.
  * Do **not** pass `implementation_start` / `implementation_end` in `PATCH /ideas/{id}` (returns `HTTP 400` disallowed property) — modify dates post-creation via `PATCH /api/v1/ideas/{id}/implementation` with `time_range: {"start": "...", "end": "..."}`.
* **Rate limiting (`HTTP 429`):** `MCPIdhall` retries automatically with exponential backoff, but prefer `page_size: 100` batched queries over loops.
* **Error format:** RFC 7807 `application/problem+json` (`title`, `detail`/`issuer`, `issue_code`, `status`).

---

## 2. Key Object Properties (`props`)

### `Idea` (Initiatives)
* **Identity & Scope:** `id`, `reference`, `title`, `plan`, `category`, `classes`, `targeted_sites`, `targeted_organizations`, `targeted_processes`, `targeted_products`, `risks`, `events`, `stakeholders`
* **Content:** `context`, `description`, `benefits`, `memo`, `tags`
* **People:** `author`, `authors`, `editor`, `approver`, `person_in_charge`, `sponsor`, `additional_members`, `implementation_coordinator`
* **Workflow & Visibility:** `current_stage`, `approval_stage`, `implementation_ending_stage`, `archived`, `confidential`, `public_draft`
* **Implementation:** `implementation_priority`, `implementation_start`, `implementation_end`, `implementation_actual_end`, `implementation_progress_value`, `implementation_progress_confidence`, `implementation_progress_comment`, `implementation_running_phase`, `implementation_tasks`
* **Timestamps:** `creation_time`, `publication_time`, `update_time`

### `IdeaFilter` (`filter` keys on `GET /ideas`)
`id`, `title`, `keywords`, `plan`, `author`, `editor`, `approver`, `person_in_charge`, `sponsor`, `additional_member`, `current_stage`, `targeted_site`, `targeted_organization`, `targeted_process`, `targeted_product`, `category`, `class`, `risk`, `stakeholder`, `event`, `archived`, `confidential`, `followed`, `tag`, `creation_time`, `publication_time`, `update_time`.

### `User` (`GET /users`)
`id`, `reference`, `first_name`, `last_name`, `email`, `phone`, `job_title`, `expertise_area`, `lang`, `manager`, `site`, `organization`, `login`, `profiles`, `ext_id`, `archived`, `creation_time`, `update_time`.

---

## 3. Verified Enums (IDhall REST API v1)

### All 13 `IdeaStage.status` Values
| Status | Meaning |
| :--- | :--- |
| `DRAFT` | Draft (not yet in live workflow) |
| `SUBMITTED` | Submitted / registered — awaiting decision |
| `DETAILS_REQUESTED` | Additional details requested from editor/author |
| `EXPERTISE_REQUESTED` | Expert assessment requested |
| `ASSESSED_BY_EXPERT` | Expert assessment completed — back to approver |
| `APPROVER_CHANGED` | Transferred to a new approver |
| `PUT_ON_HOLD` | On standby until `due_date` |
| `APPROVED` | Approved / implementation active |
| `REJECTED` | Rejected (terminal) |
| `IMPLEMENTED_WITH_SUCCESS` | Implementation finished with success (awaiting audit/closure) |
| `IMPLEMENTED_WITHOUT_SUCCESS` | Implementation finished without success (awaiting closure) |
| `CLOSED_WITH_SUCCESS` | Closed with success (terminal) |
| `CLOSED_WITHOUT_SUCCESS` | Closed without success (terminal) |

### Other Verified Enums
* **Implementation Priority (`priority`):** `HIGH`, `NORMAL`, `LOW`
* **Progress Confidence (`confidence` on implementation & tasks):** `VERY_LOW`, `LOW`, `MEDIUM`, `HIGH`, `VERY_HIGH`
* **Contribution Sentiment (`contributions.sentiment`):** `UNFAVORABLE`, `NOT_VERY_FAVORABLE`, `MIXED`, `FAVORABLE`, `VERY_FAVORABLE`
* **Effectiveness Audit Sentiment (`audits.sentiment`):** `VERY_NEGATIVE`, `NEGATIVE`, `MIXED`, `POSITIVE`, `VERY_POSITIVE`
* **Opportunity Analysis Ratings (`benefits_rating`, `achievability_rating`):** `VERY_LOW`, `LOW`, `AVERAGE`, `GOOD`, `EXCELLENT`, `AUTO`
* **Idea Resources Target Field (`POST /ideas/{id}/resources?field=...`):** `context`, `description`, `benefits`

---

## 4. Complete Workflow Transition Payloads

### Creation & Draft Publication
| Endpoint / Tool | Key Fields |
| :--- | :--- |
| `idhall_create_idea` (`POST /ideas`) | Required: `title` (<= 150 chars), `plan` (+ plan-specific required fields from `get_idea_input_availability`). Useful `extra_fields`: `benefits`, `targeted_organizations`, `category`, `sponsor`, `implementation_coordinator`, `implementation_timerange: {"start", "end"}`, `submission_options: {"approver", "comment"}`. |
| `idhall_create_idea_draft` (`POST /ideas/draft`) | Required: `title`. All other fields optional. |
| `idhall_publish_idea_draft` (`POST /ideas/{id}/publish`) | Optional `payload`: `approver` (user ID), `comment`, `comment_resources`. |

### All 10 Stage Transitions + `cancel` (`idhall_transition_idea_stage`)
| Action | Required `payload` Fields | Optional `payload` Fields | Resulting Status |
| :--- | :--- | :--- | :--- |
| `request-details` | `comment` | `due_date` (`YYYY-MM-DD`), `comment_resources` | `DETAILS_REQUESTED` |
| `request-expertise` | `addressee` (user ID), `comment` | `due_date` (`YYYY-MM-DD`), `comment_resources` | `EXPERTISE_REQUESTED` |
| `change-approver` | `addressee` (user ID), `comment` | `comment_resources` | `APPROVER_CHANGED` |
| `standby` | `due_date` (`YYYY-MM-DD`), `comment` | `comment_resources` | `PUT_ON_HOLD` |
| `approve--request-implementation-schedule` | `addressee` (user ID) | `due_date`, `comment`, `comment_resources` | `APPROVED` |
| `approve--launch-implementation` | `implementation_coordinator` (user ID), `time_range: {"start", "end"}` | `priority`, `comment`, `comment_resources` | `APPROVED` |
| `approve--end-implementation` | `implementation_coordinator` (user ID), `comment` | `status` (`IMPLEMENTED_WITH_SUCCESS` \| `IMPLEMENTED_WITHOUT_SUCCESS`), `comment_resources` | `IMPLEMENTED_*` |
| `reject` | `comment` | `rejection_reason` (ID from `idea-rejection-reasons`), `comment_resources` | `REJECTED` |
| `end-implementation` | `comment` | `status` (`IMPLEMENTED_WITH_SUCCESS` \| `IMPLEMENTED_WITHOUT_SUCCESS`), `comment_resources` | `IMPLEMENTED_*` |
| `close` | `comment` | `status` (`CLOSED_WITH_SUCCESS` \| `CLOSED_WITHOUT_SUCCESS`), `comment_resources` | `CLOSED_*` |
| `cancel` | *(none — `DELETE /ideas/{id}/stages/current`)* | — | Previous stage |

---

## 5. All 23 Reference Catalogs (`idhall_list_reference_items`)

`plans`, `perspectives`, `categories`, `classes`, `sites`, `organizations`, `processes`, `products`, `risks`, `risk-types`, `stakeholders`, `stakeholder-types`, `events`, `event-types`, `eval-scales`, `eval-units`, `user-profiles`, `action-plan-templates`, `phases-templates`, `idea-selections`, `idea-rejection-reasons`, `idea-submission-guidances`, `countries`.
