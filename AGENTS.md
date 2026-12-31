# pm-workflow-skills

This repository is the canonical source for the ten `pm-*` skills. Keep the
repository copy authoritative; do not edit an installed copy under
`~/.codex/skills` or `~/.agents/skills` as a substitute for a source change.

## Validation

- Run `bash scripts/validate-skills.sh` after changing a skill contract.
- Run `python3 scripts/validate-docs.py` after changing Markdown guidance.
- Run `python3 scripts/validate-html-prototypes.py` after changing prototype examples.
- Run `python3 -m unittest discover -s tests -v` for adapter or audit-script changes.
- Run `python3 scripts/ablation_audit.py --json` when changing installation,
  MCP, or global-agent guidance.

## Environment boundaries

The repository cannot activate changes to a user's global Codex configuration.
Proposed `AGENTS.md` and MCP changes belong under `environment/` until a human
reviews and applies them to the target machine. Never commit credentials,
machine-specific absolute paths, or a live MCP endpoint token.
