#!/usr/bin/env python3
"""Audit installed skills, global rules, and MCP configuration.

This is deliberately a static/structural audit. It does not call a model and
does not mutate the user's Codex installation. A result of ``keep`` means the
artifact is present, structurally valid, and has a source or executable
validation signal; it is not a claim that every future task needs it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tomllib
from pathlib import Path
from typing import Any


PM_SKILLS = (
    "pm-competitor-analyze",
    "pm-metrics-review",
    "pm-prd-html",
    "pm-prd-write",
    "pm-quality-audit",
    "pm-requirement-define",
    "pm-requirement-grade",
    "pm-research-synthesize",
    "pm-tapd-deliver",
    "pm-update-write",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def executable_status(command: str | None) -> str:
    if not command:
        return "missing"
    candidate = Path(command).expanduser()
    if candidate.is_absolute():
        return "available" if candidate.is_file() and os.access(candidate, os.X_OK) else "missing"
    return "available" if shutil.which(command) else "missing"


def load_toml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    with path.open("rb") as handle:
        return tomllib.load(handle)


def audit_skill_copies(repo_root: Path, codex_home: Path, agents_home: Path) -> list[dict[str, Any]]:
    rows = []
    known = set(PM_SKILLS)
    for name in PM_SKILLS:
        source = repo_root / "skills" / name / "SKILL.md"
        codex_copy = codex_home / "skills" / name / "SKILL.md"
        source_hash = sha256(source) if source.is_file() else None
        installed_hash = sha256(codex_copy) if codex_copy.is_file() else None
        rows.append(
            {
                "name": name,
                "source": source.is_file(),
                "codex_copy": codex_copy.is_file(),
                "hash_match": bool(source_hash and source_hash == installed_hash),
                "status": "keep" if source_hash and source_hash == installed_hash else "review",
            }
        )

    for root, label in ((codex_home / "skills", "codex"), (agents_home / "skills", "agents")):
        for skill_file in sorted(root.glob("*/SKILL.md")):
            name = skill_file.parent.name
            if name in known:
                continue
            rows.append(
                {
                    "name": name,
                    "source": False,
                    "installed_in": label,
                    "codex_copy": label == "codex",
                    "hash_match": None,
                    "status": "review",
                }
            )
            known.add(name)
    return rows


def audit_mcp(codex_home: Path) -> dict[str, Any]:
    config_path = codex_home / "config.toml"
    config = load_toml(config_path)
    servers = config.get("mcp_servers", {})
    rows = []
    for name, value in sorted(servers.items()):
        command = value.get("command") if isinstance(value, dict) else None
        enabled = value.get("enabled", True) if isinstance(value, dict) else True
        command_status = executable_status(command)
        rows.append(
            {
                "name": name,
                "enabled": bool(enabled),
                "command_status": command_status,
                "status": "keep" if enabled and command_status == "available" else "review",
            }
        )
    return {"config_exists": config_path.is_file(), "servers": rows}


def audit_agents(codex_home: Path) -> dict[str, Any]:
    path = codex_home / "AGENTS.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    config = load_toml(codex_home / "config.toml")
    configured_servers = set(config.get("mcp_servers", {}))
    mentions_node_repl = "node_repl" in text
    return {
        "exists": path.is_file(),
        "mentions_node_repl": mentions_node_repl,
        "node_repl_configured": "node_repl" in configured_servers,
        "stale_node_repl_rule": mentions_node_repl and "node_repl" not in configured_servers,
        "status": "review" if mentions_node_repl and "node_repl" not in configured_servers else "keep",
    }


def audit(repo_root: Path, codex_home: Path, agents_home: Path) -> dict[str, Any]:
    skills = audit_skill_copies(repo_root, codex_home, agents_home)
    return {
        "repo": str(repo_root),
        "skill_count": len(skills),
        "skills": skills,
        "mcp": audit_mcp(codex_home),
        "agents": audit_agents(codex_home),
        "limitations": [
            "This audit cannot measure model-quality deltas without a controlled prompt/evaluation set.",
            "Historical prompt logs contain injected context, so textual mention counts are not usage telemetry.",
        ],
    }


def print_report(result: dict[str, Any]) -> None:
    print(f"skills={result['skill_count']}")
    print(f"agents_status={result['agents']['status']}")
    for row in result["mcp"]["servers"]:
        print(f"mcp.{row['name']}={row['status']} ({row['command_status']}, enabled={row['enabled']})")
    for row in result["skills"]:
        if row["name"] in PM_SKILLS or row["status"] != "keep":
            print(f"skill.{row['name']}={row['status']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")))
    parser.add_argument("--agents-home", type=Path, default=Path.home() / ".agents")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    result = audit(args.repo_root.expanduser(), args.codex_home.expanduser(), args.agents_home.expanduser())
    if args.as_json:
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        print_report(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
