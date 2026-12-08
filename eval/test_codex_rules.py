#!/usr/bin/env python3
"""Check installer rules with the real Codex policy evaluator (requires codex)."""
import json
from pathlib import Path
import subprocess
import tempfile

installer = (Path(__file__).resolve().parents[1] / "install.sh").read_text()
rules = installer.split("<<'RULES'\n", 1)[1].split("\nRULES", 1)[0]
with tempfile.NamedTemporaryFile(mode="w", suffix=".rules") as policy:
    policy.write(rules)
    policy.flush()
    for prefix in ([], ["rtk"]):
        for command, allowed in (
            (["gh", "pr", "diff", "https://github.com/o/r/pull/19"], True),
            (["gh", "pr", "view", "19"], True),
            (["gh", "repo", "view"], True),
            (["gh", "api", "user", "--jq", ".login"], True),
            (["git", "fetch", "origin", "main", "--quiet"], True),
            (["git", "push", "origin", "main"], False),
            (["gh", "pr", "merge", "19"], False),
            (["gh", "api", "repos/o/r/issues", "--method", "POST"], False),
        ):
            result = subprocess.run(
                ["codex", "execpolicy", "check", "--rules", policy.name, *prefix, *command],
                check=True, capture_output=True, text=True,
            )
            decision = json.loads(result.stdout).get("decision")
            assert (decision == "allow") == allowed, (prefix + command, result.stdout)
print("Codex rules: plain/RTK reads and fetch allowed; push/merge/API writes unmatched")
