from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.ablation_audit import audit_agents, audit_mcp, audit_skill_copies


class AblationAuditTests(unittest.TestCase):
    def test_matching_codex_copy_is_keep(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "skills" / "pm-competitor-analyze"
            source.mkdir(parents=True)
            (source / "SKILL.md").write_text("same", encoding="utf-8")
            installed = root / "codex" / "skills" / source.name
            installed.mkdir(parents=True)
            (installed / "SKILL.md").write_text("same", encoding="utf-8")
            rows = audit_skill_copies(root, root / "codex", root / "agents")
            row = next(item for item in rows if item["name"] == source.name)
            self.assertEqual(row["status"], "keep")
            self.assertTrue(row["hash_match"])

    def test_stale_node_repl_rule_is_review(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            (home / "AGENTS.md").write_text("use node_repl", encoding="utf-8")
            (home / "config.toml").write_text("[mcp_servers.pencil]\ncommand='pencil'\n", encoding="utf-8")
            result = audit_agents(home)
            self.assertTrue(result["stale_node_repl_rule"])
            self.assertEqual(result["status"], "review")

    def test_disabled_missing_command_is_review_not_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            (home / "config.toml").write_text(
                "[mcp_servers.example]\ncommand='definitely-not-installed'\nenabled=false\n",
                encoding="utf-8",
            )
            result = audit_mcp(home)
            self.assertEqual(result["servers"][0]["status"], "review")
            self.assertFalse(result["servers"][0]["enabled"])


if __name__ == "__main__":
    unittest.main()
