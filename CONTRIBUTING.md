# Contributing to MCPIdhall / Contribuer à MCPIdhall

Thank you for your interest in contributing to **MCPIdhall**! / Merci pour votre intérêt pour **MCPIdhall** !

## Development Setup / Environnement de développement

```bash
git clone https://github.com/smilebob/MCPIdhall.git
cd MCPIdhall
uv sync --extra dev
```

## Quality & Security Checks (Required Before PR)

```bash
uv run ruff check src tests
uv run mypy src
uv run pip-audit --skip-editable
uv run pytest -v
```

## Privacy & Security Rules / Règles de confidentialité

* **Never commit secrets, JWT tokens, personal emails, or real corporate/tenant IDhall URLs.** Always use `https://example.idhall.com` or `https://mon-entreprise.idhall.com` in tests and documentation.
* Keep `Dockerfile` builder and runtime stages pinned to the same Python minor version.
* For security vulnerabilities, please follow [`SECURITY.md`](SECURITY.md) instead of opening a public issue.

## Pull Request Process

1. Fork the repository and create a feature branch (`feat/...` or `fix/...`).
2. Add or update unit tests in `tests/` for your changes.
3. Ensure all quality/security checks pass with zero errors.
4. Open a Pull Request describing the motivation and verification steps.
