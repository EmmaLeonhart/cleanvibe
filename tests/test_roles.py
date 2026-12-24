"""Roles (Emma, 2026-12-22): every project is a servant, a worker or a
manager. A new one starts as a servant; only the user's instruction changes it,
never silence. The hook keeps a servant's loop ticks from the model, and turns
an undecided older project into a worker after an hour of asking."""

import io
import json
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cleanvibe import project, templates
from cleanvibe.skills import SKILLS
from tests.test_intent_staleness import _run_hook

LOOP = "[cleanvibe cron] First run python .claude/scripts/presence.py."


def _new(role=None):
    proj = Path(tempfile.mkdtemp()) / "tea-notes"
    with redirect_stdout(io.StringIO()):
        project.new_project(proj, no_claude=True)
    if role:
        _file(proj).write_text(role + "\n", encoding="utf-8")
    return proj


def _file(proj, name="ROLE"):
    return proj / ".claude" / name


def _role(proj):
    return _file(proj).read_text(encoding="utf-8").strip()


def _blocked(result):
    try:
        return json.loads(result.stdout.strip().splitlines()[-1]).get("decision") == "block"
    except (ValueError, IndexError):
        return False


class HookTests(unittest.TestCase):
    def test_a_new_project_is_a_servant_and_its_loop_is_blocked(self):
        proj = _new()
        self.assertEqual(_role(proj), "servant")
        self.assertFalse(_file(proj, "MODE").exists())
        self.assertTrue(_blocked(_run_hook(proj, LOOP)))
        self.assertFalse(_blocked(_run_hook(proj, "hello, what is going on?")))
        self.assertFalse(_blocked(_run_hook(proj, "[cleanvibe cron] Thirty-minute intake: follow ...")))

    def test_workers_and_managers_loop(self):
        for role in ("task", "worker", "manager"):
            with self.subTest(role=role):
                proj = _new(role)
                self.assertFalse(_blocked(_run_hook(proj, LOOP)))
                self.assertEqual(_role(proj), role)

    def test_before_the_role_file_the_old_mode_still_counts(self):
        proj = _new()
        _file(proj).unlink()
        self.assertFalse(_blocked(_run_hook(proj, LOOP)))
        _file(proj, "MODE").write_text("conversation\n", encoding="utf-8")
        self.assertTrue(_blocked(_run_hook(proj, LOOP)))

    def test_undecided_starts_its_hour_when_first_seen(self):
        proj = _new("undecided")
        out = _run_hook(proj, "hello").stdout
        self.assertIn("role is undecided, with 60 minutes left", out)
        word, since = _role(proj).split()
        self.assertEqual(word, "undecided")
        self.assertLess(abs(time.time() - float(since)), 60)

    def test_undecided_becomes_a_worker_after_the_hour(self):
        proj = _new(f"undecided {time.time() - 3000:.0f}")
        _run_hook(proj, LOOP)
        self.assertTrue(_role(proj).startswith("undecided"))
        _file(proj).write_text(f"undecided {time.time() - 3700:.0f}\n", encoding="utf-8")
        self.assertIn("now a worker", _run_hook(proj, LOOP).stdout)
        self.assertEqual(_role(proj), "worker")
        self.assertNotIn("worker", _run_hook(proj, LOOP).stdout)


class RefreshTests(unittest.TestCase):
    def _refreshed(self, setup):
        proj = _new()
        _file(proj).unlink()
        setup(proj)
        self.assertIn(".claude/ROLE", project.refresh_project(proj))
        return _role(proj)

    def test_older_projects_get_a_first_role(self):
        self.assertEqual(self._refreshed(lambda p: None), "undecided")
        self.assertEqual(self._refreshed(
            lambda p: _file(p, "MODE").write_text("work\n", encoding="utf-8")), "undecided")
        self.assertEqual(self._refreshed(
            lambda p: _file(p, "MODE").write_text("conversation\n", encoding="utf-8")), "servant")

        def manager(p):
            (p / "config").mkdir()
            (p / "config" / "logon-projects.txt").write_text("tea\n", encoding="utf-8")
        self.assertEqual(self._refreshed(manager), "manager")

    def test_an_existing_role_is_kept(self):
        proj = _new("manager")
        self.assertNotIn(".claude/ROLE", project.refresh_project(proj))
        self.assertEqual(_role(proj), "manager")

    def test_a_task_role_is_renamed_worker(self):
        proj = _new("task")
        self.assertIn(".claude/ROLE", project.refresh_project(proj))
        self.assertEqual(_role(proj), "worker")


class WordingTests(unittest.TestCase):
    def test_no_mode_words_are_left_in_what_ships(self):
        shipped = {"rules": templates.v2_rules_md(),
                   "resume": templates.v2_resume_prompt("C:/x"),
                   "first": templates.v2_first_prompt("C:/x", False), **SKILLS}
        for name, text in shipped.items():
            for old in ("Mode check", "work mode", "chat mode", "Conversation check", ".claude/MODE"):
                with self.subTest(name=name, old=old):
                    self.assertNotIn(old.lower(), text.lower())


if __name__ == "__main__":
    unittest.main()
