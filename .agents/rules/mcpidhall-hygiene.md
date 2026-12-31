---
trigger: always_on
---

# MCPIdhall Repository Hygiene & Security Invariants

1. **Public Open-Source Privacy (Zero Tenant Leakage):**
   - Never commit secrets, JWTs, personal emails, `/home/<user>` paths, or real corporate/tenant names or URLs in any tracked file (code, docs, tests, skills, or handover notes).
   - Always use generic placeholders (`https://example.idhall.com`, `https://mon-entreprise.idhall.com`, `<your_idhall_jwt_token>`).

2. **Docker Multi-Stage Python Parity & Zero-CVE Policy:**
   - Keep `Dockerfile` builder (`uv:pythonX.Y-bookworm-slim`) and runtime (`python:X.Y-slim-bookworm`) pinned to the **exact same Python minor version** so `/app/.venv` stays ABI-compatible.
   - Retain `apt-get upgrade` and removal of unused system `pip`/`setuptools`/`wheel` (`/usr/local/lib/python*/site-packages/...`) in the runtime stage to keep Trivy `CRITICAL`/`HIGH` CVEs at `0`.

3. **Pre-Push Quality & Skill Integrity Gate:**
   - Before committing or pushing to `main`, run and confirm zero errors on:
     `uv run ruff check src tests scripts`, `uv run mypy src`, `uv run pip-audit --skip-editable`, and `uv run pytest -v` (which includes `tests/test_skill_integrity.py`).
   - Whenever `skills/idhall/` is updated, sync it to `~/.gemini/config/skills/idhall/`.

4. **Bilingual Documentation (FR / EN) & Antigravity Prompt Gate (Before Every Commit):**
   - **Every user-facing document must be maintained in both French and English** (`README.md` / `README.fr.md`, `docs/USER_GUIDE.md` / `docs/GUIDE_UTILISATEUR.md`, `docs/DOCKER_PORTAINER_GUIDE.md` / `docs/GUIDE_DOCKER_PORTAINER.md`, `docs/IT_SECURITY_BRIEF.md` / `docs/DSI_SECURITY_BRIEF.md`, `SECURITY.md`, `docs/ANTIGRAVITY_SETUP_PROMPT.md`).
   - Before every commit, verify that all documentation reflects the current state of the codebase (tool count, environment variables, security defaults, version numbers, Docker flags).
   - Before every commit, explicitly verify that `docs/ANTIGRAVITY_SETUP_PROMPT.md` (both English and French prompts) is up to date with the current transport modes, skill file list, install paths, and configuration format.
   - Keep the 4 colocated architecture contracts (`EGM.md`, `src/EGM.md`, `src/mcp_idhall/EGM.md`, `scripts/EGM.md`) aligned when interfaces, invariants, or side effects change, archive EGM drift reports under `docs/egm/`, and keep local maintainer notes in `docs/HANDOVER.md` (gitignored).
