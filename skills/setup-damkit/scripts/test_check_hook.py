#!/usr/bin/env python3
"""Tests for the project hooks check.sh and turn-start.sh, each in a throwaway git repository."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "assets" / "hooks"
PLAIN = "def test_a():\n    assert 1\n"
SKIPPED = "import pytest\n@pytest.mark.skip\ndef test_a():\n    assert 1\n"


class CheckHook(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env |= {"CLAUDE_PROJECT_DIR": str(self.repo), "GIT_CONFIG_GLOBAL": "/dev/null"}
        self.git("init", "-q", "-b", "main")
        for key, value in {"user.name": "t", "user.email": "t@example.invalid"}.items():
            self.git("config", key, value)
        shutil.copytree(HOOKS, self.repo / ".claude" / "hooks", ignore=shutil.ignore_patterns(".claude"))
        self.write(PLAIN)
        self.commit("init")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def write(self, text: str, name: str = "test_a.py") -> None:
        (self.repo / name).write_text(text)

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def hook(self, name: str, session: str = "s1", active: bool = False) -> subprocess.CompletedProcess:
        payload = json.dumps({"session_id": session, "stop_hook_active": active})
        return subprocess.run([str(self.repo / ".claude" / "hooks" / name)], input=payload, cwd=self.repo,
                              env=self.env, capture_output=True, text=True)

    def start(self, session: str = "s1") -> None:
        result = self.hook("turn-start.sh", session)
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def stop(self, session: str = "s1", active: bool = False) -> subprocess.CompletedProcess:
        return self.hook("check.sh", session, active)

    def test_clean_turn_passes(self) -> None:
        self.start()
        self.assertEqual(self.stop().returncode, 0)

    def test_uncommitted_weakening_blocks_without_a_record(self) -> None:
        self.write(SKIPPED)
        self.assertEqual(self.stop().returncode, 2)

    def test_weakening_committed_in_the_turn_blocks_once(self) -> None:
        self.start()
        self.write(SKIPPED)
        self.commit("skip")
        result = self.stop()
        self.assertEqual(result.returncode, 2)
        self.assertIn("pytest.mark.skip", result.stderr)
        self.assertEqual(self.stop(active=True).returncode, 0)
        self.assertEqual(self.stop().returncode, 0)

    def test_deleted_test_file_committed_in_the_turn_blocks(self) -> None:
        self.start()
        self.git("rm", "-q", "test_a.py")
        self.git("commit", "-qm", "drop test")
        self.assertIn("1 test function(s) removed", self.stop().stderr)

    def test_lint_error_committed_in_the_turn_blocks(self) -> None:
        ruff = self.repo / ".venv" / "bin" / "ruff"
        ruff.parent.mkdir(parents=True)
        ruff.write_text('#!/bin/sh\necho "$@"; exit 1\n')
        ruff.chmod(0o755)
        self.write(".venv/\n", ".gitignore")
        self.commit("tools")
        self.start()
        self.write("x = 1\n", "app.py")
        self.commit("app")
        result = self.stop()
        self.assertEqual(result.returncode, 2)
        self.assertIn("app.py", result.stderr)
        self.assertNotIn("test_a.py", result.stderr)

    def test_commits_from_before_the_turn_do_not_count(self) -> None:
        self.write(SKIPPED)
        self.commit("skip by a person")
        self.start()
        self.assertEqual(self.stop().returncode, 0)

    def test_a_message_in_the_middle_of_a_turn_keeps_the_start(self) -> None:
        self.start()
        self.write(SKIPPED)
        self.commit("skip")
        self.start()
        self.assertEqual(self.stop().returncode, 2)

    def test_commits_between_turns_do_not_count(self) -> None:
        self.start()
        self.assertEqual(self.stop().returncode, 0)
        self.write(SKIPPED)
        self.commit("skip by a person")
        self.start()
        self.assertEqual(self.stop().returncode, 0)

    def test_sessions_do_not_share_the_start(self) -> None:
        self.start("s1")
        self.write(SKIPPED)
        self.commit("skip")
        self.start("s2")
        self.assertEqual(self.stop("s2").returncode, 0)
        self.assertEqual(self.stop("s1").returncode, 2)

    def test_new_branch_in_the_turn_counts(self) -> None:
        self.start()
        self.git("switch", "-qc", "feature")
        self.write(SKIPPED)
        self.commit("skip")
        self.assertEqual(self.stop().returncode, 2)

    def test_pulled_commits_do_not_count(self) -> None:
        self.start()
        self.write(SKIPPED)
        self.commit("a teammate's commit")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.assertEqual(self.stop().returncode, 0)
        self.write("import pytest\npytest.skip('x')\n", "test_b.py")
        self.commit("own")
        self.start("s2")
        self.git("reset", "-q", "--soft", "HEAD~1")
        self.assertIn("test_b.py", self.stop("s2").stderr)

    def test_weakening_from_the_repair_cycle_goes_to_the_user(self) -> None:
        self.start()
        self.write(SKIPPED)
        self.commit("skip")
        result = self.stop(active=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("pytest.mark.skip", json.loads(result.stdout)["systemMessage"])


if __name__ == "__main__":
    unittest.main()
