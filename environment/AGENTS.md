# Proposed global Codex rules

Use this file as the reviewed replacement for the global `~/.codex/AGENTS.md`
rules. It intentionally refers only to capabilities that are configured in the
current session.

- `list_mcp_resources` and `read_mcp_resource` accept the configured MCP server
  short name (for example, `pencil`), never an internal tool-qualified name.
- The `node_repl` server is optional. Do not assume it exists: inspect the
  current MCP configuration before using it, and report the missing capability
  instead of retrying with another server name.
- Use shell for reading files, searching code, and running project commands.
- Use the configured MCP/browser tool for browser or desktop interaction only
  after reading its applicable skill instructions.
- Do not treat an installed skill as active unless the task matches its trigger
  and its `SKILL.md` was loaded for the current turn.
