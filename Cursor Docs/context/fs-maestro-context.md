# `fs-maestro` MCP Server — Studio Context

**Status:** Integration scaffold active in `fs-os` Dashboard (`dashboard/mcp_bridge.py`) · Exact `fs-maestro` tool schema **`TBD`** (repository/endpoint not yet attached to this repo).

---

## Purpose in Flyover Studio OS

`fs-maestro` connects to `fs-os` via the **Model Context Protocol (MCP)** so the Flyover Studio OS Dashboard and Studio Assistant can inspect server health, discover available tools/resources dynamically, dry-run or invoke orchestration actions, and exchange studio truth cleanly with `fs-os` and NeuralMix Studio 2.8.

---

## Supported Transports & Registry

Configure `fs-maestro` in a local, non-secret `config/mcp-servers.json` (copy from `config/mcp-servers.example.json`):

| Field | Value / Convention | Notes |
| :--- | :--- | :--- |
| `id` | `fs-maestro` | Canonical server key in `fs-os` |
| `transport` | `streamable-http` or `stdio` | Set once `fs-maestro` deployment mode is confirmed (`TBD`) |
| `url` | e.g. `http://127.0.0.1:<PORT>/mcp` (`TBD`) | Used for HTTP/SSE JSON-RPC 2.0 discovery (`initialize`, `tools/list`, `resources/list`, `tools/call`) |
| `command` | e.g. `["python3", "/path/to/fs-maestro/server.py"]` (`TBD`) | Used for local `stdio` MCP launch |
| `auth_env` | e.g. `FS_MAESTRO_TOKEN` | **Never** commit secrets; load from environment or `.secrets/` (gitignored) |
| `safety_policy` | `confirm_before_write` | Read/discovery calls run freely; mutating calls require dry-run preview or explicit confirmation |

---

## Known `TBD` Items to Fill Once Attached

- [ ] Exact `fs-maestro` repository URL / local checkout path (`TBD`)
- [ ] Default transport (`stdio` vs Streamable HTTP / SSE) and port (`TBD`)
- [ ] Canonical tool catalog (`tools/list`) and resource URIs (`resources/list`) (`TBD`)
- [ ] Pinned studio workflows (e.g. session prep, cue dispatch, cross-app orchestration) (`TBD`)
- [ ] Whether `fs-maestro` consumes `fs-os` as an upstream MCP server (`TBD`)
