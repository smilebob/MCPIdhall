# src

## Overview
Source root containing the installable `mcp_idhall` Python package defined in `pyproject.toml`.

## Subdirectories & Boundaries
- `mcp_idhall`: [./mcp_idhall/EGM.md](./mcp_idhall/EGM.md) - FastMCP server package implementing per-user JWT/SSRF authentication, local API catalog lookup, resilient async HTTP client with audit logging and read-only guard, ASGI security middleware, `/health` endpoint, and 34 MCP tools for the IDhall REST API v1.
