# Tasks

## 1. Glama TDQS v1.2 Verification & Re-inspection

- [x] 1.1 Verify local Glama listing metadata (`glama.json` maintainer `smilebob`, score badge URL in `README.md` / `README.fr.md`, and `uv run pytest -v tests/test_mcp_idhall.py -k test_all_tools_meet_tdqs_schema_standards`) and confirm the local TDQS anti-regression test passes
- [x] 1.2 Open `https://glama.ai/mcp/servers/smilebob/MCPIdhall/admin`, trigger *Sync / Re-inspect* if `v0.4.0` has not been re-indexed yet, and verify the public Glama server page and badge reflect the updated TDQS v1.2 Tier A score

## 2. Community Distribution Tracking (`awesome-mcp-servers#22276`)

- [x] 2.1 Inspect `https://github.com/punkpeye/awesome-mcp-servers/pull/22276` (CI checks, review comments, and mergeability) and confirm whether any maintainer feedback or listing adjustment is requested
- [x] 2.2 If maintainer feedback requires a PR update, address it on the fork branch and verify all PR checks pass; once merged (or closed), confirm the final PR state *(verified `OPEN`/`CLEAN` with 0 requested changes on 2026-12-31 — moved to passive watch in Bucket C per `/grill-me` triage)*

## 3. Operational Closure

- [x] 3.1 Update local maintainer notes in `docs/HANDOVER.md` (gitignored) and Bucket B checkboxes in `docs/plans/2026-12-31_DOC_EGM_ALIGNMENT_PLAN.md` with the verified Glama score and PR `#22276` outcome, and confirm `uv run pytest -v tests/test_repo_contract.py` passes with zero leak or contract regressions

## Workflow follow-up

- Archive the change (`openspec-archive-change`) once both external tracks are verified and closed.
