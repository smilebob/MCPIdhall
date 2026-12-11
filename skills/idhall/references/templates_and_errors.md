# IDhall Error Recovery Matrix & Operational Templates

Load this reference **only** when recovering from an IDhall API error or formatting a structured report/declaration.

---

## 1. RFC 7807 Error Recovery Matrix (Zero Blind Retries)

Never loop on `4xx` errors. Match the HTTP status / `issue_code` below and apply the exact single-step fix:

| HTTP / `issue_code` | Verified Cause | Immediate Action |
| :--- | :--- | :--- |
| `400` (`issue_code=1`) | Unknown property or filter key (e.g., `filter.last_name` on `/users`, or `implementation_start` in stage payload) | Check exact key in `api_cheatsheet.md` (`UserFilter.name`, `OrganizationFilter.title`, `time_range`) and retry **once**. |
| `400` (`issue_code=2`) | Disallowed property on this endpoint (e.g., `implementation_start` on `PATCH /ideas/{id}`) | Switch to the dedicated endpoint (e.g., `PATCH /api/v1/ideas/{id}/implementation` with `time_range`). |
| `400` (`issue_code=7`) | Missing required parameter (e.g., `plan` on `post-input-availability`, or a plan-required field on `POST /ideas`) | Supply the missing parameter (`plan_id`, `targeted_organizations`, etc.) and retry **once**. |
| `400` (`issue_code=2015`) | Missing start date on `approve--launch-implementation` | Include `time_range: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}` in `payload`. |
| `401` | Expired or invalid JWT token | **Do not retry.** Ask the user to generate a fresh JWT in *My Account > Login & Security > REST API Tokens*. |
| `403` | Insufficient RBAC permission OR `IDHALL_READ_ONLY=true` on MCP server | **Do not retry.** Explain clearly whether read-only mode or user RBAC blocks the action. |
| `404` (`issue_code=12`) | Initiative, task, or reference ID does not exist (or is hidden by confidentiality RBAC) | **Do not retry.** Confirm the exact ID with the user. |
| `405` (`issue_code=2120`) | Task or implementation progress update attempted while initiative is NOT in `APPROVED` (in implementation) | **Do not retry.** Inform the user of the current stage and ask if they want to transition to implementation first. |
| `405` (`issue_code=2121`) | Decision transition (`approve--*`, `reject`, etc.) attempted while initiative is NOT awaiting decision (e.g., still `DRAFT`) | Call `idhall_get_idea_stage(idea_id)` **once**, report exact `status`, and let the user decide next step (publish or transition via UI). |
| `429` | Server rate limit hit | `MCPIdhall` retries automatically with exponential backoff; if still failing, reduce parallelism and batch with `page_size: 100`. |

---

## 2. Concise Operational Templates

### A. Initiative Declaration (Field-First Structure)
* **Title (`<= 150 chars`):** `[Action/Improvement] – [Perimeter / Contract / Site]`
* **Context (`context`):** Concrete field observation, operational friction, current workaround, and why change is needed now.
* **Description (`description`):** Proposed action or evaluation steps, scope covered, and any non-IDhall contact (`Business contact: First Last (Scope)`).
* **Expected Benefits (`benefits`):** Clear, measurable or objective outcome expected (time saved, cost clarity, risk reduction, quality gain).

### B. Portfolio Cockpit Report
```markdown
### Portfolio Summary
| Active | Awaiting Decision | Ready to Close | Imminent (<=60d) | Overdue | Avg Progress |
| :---: | :---: | :---: | :---: | :---: | :---: |
| X | X | X | X | X | X% |

#### P1 — Awaiting Decision / Action
| ID | Status | Due Date | Title |
| :--- | :--- | :--- | :--- |

#### P4 — Overdue (< 100%)
| ID | Due Date | Progress | Confidence | Title |
| :--- | :--- | :---: | :--- | :--- |
```
*(Omit empty buckets; finish with 2–3 concrete next-step offers. If the report will be shared broadly, confirm `confidential: false` filtering.)*

### C. Opportunity Analysis Summary
* **Benefits rating (`benefits_rating`):** `VERY_LOW` | `LOW` | `AVERAGE` | `GOOD` | `EXCELLENT` — *1-line factual justification*.
* **Achievability rating (`achievability_rating`):** `VERY_LOW` | `LOW` | `AVERAGE` | `GOOD` | `EXCELLENT` — *1-line effort/risk justification*.
* **Recommendation:** Launch / Request expertise / Standby / Reject.

### D. Effectiveness Verification (`audit`) & Closure Note
* **Expected vs Observed:** Compare initial `benefits` against actual field results after rollout.
* **Audit sentiment (`audits.sentiment`):** `VERY_POSITIVE` | `POSITIVE` | `MIXED` | `NEGATIVE` | `VERY_NEGATIVE`.
* **Sustainability / Next steps:** Standardize, replicate to other sites, or close (`CLOSED_WITH_SUCCESS` / `CLOSED_WITHOUT_SUCCESS`).

### E. Post-Contribution Action Proposal (W6)
```markdown
#### Proposed Action-Plan Tasks (confirm to create)
| Type | Suggested Title | Owner | Target Date | Notes / External Contact |
| :--- | :--- | :--- | :--- | :--- |
| Own action | ... | Current user | YYYY-MM-DD / — | ... |
| Third-party follow-up | Follow up with [Name] on ... | Current user | YYYY-MM-DD / — | External contact: [Name (Scope)] |

#### Existing Tasks to Update (if any)
| Task ID | Current Progress | Suggested Progress | Reason from Contribution |
| :--- | :---: | :---: | :--- |
```
