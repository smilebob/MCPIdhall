# Proposal

## Why

`MCPIdhall` `v0.4.0` is functionally complete and hardened (34 TDQS Tier A tools, 95.74% test coverage, zero-CVE multi-arch Docker image, and aligned FR/EN documentation from Bucket A), but two external visibility and distribution tracks remain unclosed: confirming the recalculated Glama TDQS v1.2 score on `v0.4.0` and tracking the community listing PR `punkpeye/awesome-mcp-servers#22276` to merge. Closing Bucket B finishes the `v0.4.0` release lifecycle without introducing premature code scope.

## What Changes

- **Glama TDQS v1.2 Verification & Re-inspection:** Verify local listing metadata (`glama.json`, `README.md` / `README.fr.md` score badge, `test_all_tools_meet_tdqs_schema_standards`), trigger a manual *Sync / Re-inspect* on the Glama admin console for `v0.4.0`, and confirm the Tier A score is live.
- **External PR Tracking (`awesome-mcp-servers#22276`):** Inspect the status, CI checks, and maintainer comments on `https://github.com/punkpeye/awesome-mcp-servers/pull/22276`, resolve any requested listing/metadata adjustments if needed, and record final merge/closure status.
- **Local Operational Closure:** Update local maintainer notes (`docs/HANDOVER.md`, gitignored) and Bucket B checkboxes in `docs/plans/2026-12-31_DOC_EGM_ALIGNMENT_PLAN.md` once both external tracks are verified.
- **Explicitly Out of Scope:** Zero production code changes (`src/mcp_idhall/*.py`, `scripts/*.py`), zero `EGM.md` edits (3 Medium drift items remain in Bucket C), zero PyPI/`uvx` packaging or new MCP tools (Bucket C), and no version bump beyond `0.4.0`.

## Capabilities

### New Capabilities
- *(None — `skip_specs: true` is set in `.openspec.yaml` because Bucket B introduces no new runtime or protocol-level system behavior.)*

### Modified Capabilities
- *(None — no existing spec requirements change.)*

## Impact

- **Repository metadata verified (read-only unless external feedback requires a fix):** `glama.json`, `server.json`, `README.md`, `README.fr.md`, `llms.txt`, `tests/test_mcp_idhall.py` (`test_all_tools_meet_tdqs_schema_standards`).
- **External platforms:** Glama MCP directory (`glama.ai/mcp/servers/smilebob/MCPIdhall`) and GitHub external repository (`punkpeye/awesome-mcp-servers#22276`).
- **Local tracking docs:** `docs/HANDOVER.md` (gitignored) and `docs/plans/2026-12-31_DOC_EGM_ALIGNMENT_PLAN.md`.
