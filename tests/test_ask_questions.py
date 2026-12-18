"""A waiting question is asked, never listed (Emma, 2026-12-18).

A research question sat six days as a status-list entry and a label
("NE-6: four answers for notes 61 and 62") while Emma was home and chatting;
asked plainly at every idle tick it was answered within minutes, and she called
the repeated asking "good behavior" and "actually useful". needs.py keeps the
exact question and prints it with `ask`; the rules, the resume prompt and the
skills say to put it to the user word for word, again and again.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import types
import unittest
import datetime as dt
from pathlib import Path

from cleanvibe import skills, templates


def _load_needs():
    name = "needs_ask_under_test"
    mod = types.ModuleType(name)
    mod.__file__ = str(Path(tempfile.gettempdir()) / "x" / ".claude" / "scripts" / "needs.py")
    sys.modules[name] = mod
    exec(compile(templates.NEEDS_PY, "needs.py", "exec"), mod.__dict__)
    return mod


class AskTests(unittest.TestCase):
    def setUp(self):
        self.needs = _load_needs()
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "NEEDS-USER.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.needs.main(["--file", str(self.path), *args])
        return code, out.getvalue(), err.getvalue()

    def test_attention_needs_a_question(self):
        code, _, err = self.run_cli(
            "add", "--kind", "decision", "--needs", "attention", "--title", "T",
            "--do", "D", "--blocks", "B", "--where", "W", "--default", "X")
        self.assertEqual(code, 2)
        self.assertIn("--question", err)
        self.assertFalse(self.path.exists())

    def test_conversation_needs_a_question(self):
        code, _, err = self.run_cli(
            "add", "--kind", "conversation", "--title", "T",
            "--do", "D", "--blocks", "B", "--where", "W")
        self.assertEqual(code, 2)
        self.assertIn("--question", err)

    def test_body_action_needs_no_question(self):
        code, _, _ = self.run_cli(
            "add", "--kind", "action", "--needs", "body", "--title", "Log in",
            "--do", "Log in to the registrar.", "--blocks", "B", "--where", "at the PC")
        self.assertEqual(code, 0)

    def test_question_is_stored_and_parses(self):
        q = "If a nice person misgenders you again after you corrected them, do they move toward the antagonist group?"
        code, _, _ = self.run_cli(
            "add", "--kind", "decision", "--needs", "attention", "--title", "Notes 61 and 62",
            "--question", q, "--do", "Answer for the notes.", "--blocks", "Notes 61 and 62",
            "--where", "anywhere", "--default", "leave the notes open")
        self.assertEqual(code, 0)
        self.assertIn(f"- **question:** {q}", self.path.read_text(encoding="utf-8"))
        self.assertEqual(self.run_cli("check")[0], 0)

    def test_ask_prints_full_questions_oldest_first(self):
        n = self.needs
        n.add(self.path, title="New", kind="decision", needs="attention", default="x",
              question="Newer question?", do="d", blocks="b", where="w", today=dt.date(2026, 12, 17))
        n.add(self.path, title="Old", kind="decision", needs="attention", default="x",
              question="Older question?", do="d", blocks="b", where="w", today=dt.date(2026, 12, 12))
        n.add(self.path, title="Body", kind="action", needs="body",
              do="Plug in the drive.", blocks="b", where="at the PC", today=dt.date(2026, 12, 13))
        n.add(self.path, title="Done", kind="decision", needs="attention", default="x",
              question="Answered question?", do="d", blocks="b", where="w", today=dt.date(2026, 12, 1))
        n.set_status(self.path, "NE-4", "done 2026-12-02")
        code, out, _ = self.run_cli("ask")
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("Older question?"))
        self.assertTrue(lines[1].startswith("Plug in the drive."))  # no question: its do
        self.assertTrue(lines[2].startswith("Newer question?"))
        self.assertNotIn("Answered", out)

    def test_ask_includes_holds_whose_date_has_passed(self):
        n = self.needs
        n.add(self.path, title="Held", kind="decision", needs="attention", default="x",
              question="Held question?", do="d", blocks="b", where="w", today=dt.date(2026, 11, 21))
        n.set_status(self.path, "NE-1", "hold until 2026-12-03")
        n.add(self.path, title="Later", kind="decision", needs="attention", default="x",
              question="Later question?", do="d", blocks="b", where="w", today=dt.date(2026, 11, 22))
        n.set_status(self.path, "NE-2", "hold until 2999-01-01")
        code, out, _ = self.run_cli("ask")
        self.assertIn("Held question?", out)
        self.assertNotIn("Later question?", out)

    def test_ask_with_nothing_waiting(self):
        code, out, _ = self.run_cli("ask")
        self.assertEqual(code, 0)
        self.assertIn("nothing waits", out)

    def test_old_records_without_question_still_parse(self):
        self.path.write_text(
            "# Needs you\n\n## NE-1: Old\n- **kind:** decision\n- **do:** Pick one.\n"
            "- **blocks:** b\n- **where:** w\n- **raised:** 2026-12-01\n- **status:** open\n"
            "- **needs:** attention\n- **default:** a\n", encoding="utf-8")
        code, out, _ = self.run_cli("ask")
        self.assertEqual(code, 0)
        self.assertIn("Pick one.", out)


class AskRuleTextTests(unittest.TestCase):
    def test_rules_say_ask_never_list(self):
        rules = templates.v2_rules_md()
        self.assertIn("A waiting question is asked, never listed", rules)
        self.assertIn("needs.py ask", rules)
        self.assertIn("at every idle tick", rules)
        self.assertIn("natural pause", rules)

    def test_resume_prompt_asks_the_oldest_question(self):
        prompt = templates.v2_resume_prompt(None)
        self.assertIn("needs.py ask", prompt)
        self.assertIn("word for word", prompt)

    def test_loop_idle_tick_asks(self):
        loop = skills.SKILLS["autonomous-loop"]
        self.assertIn("needs.py ask", loop)
        self.assertIn("A label", loop)

    def test_needs_user_skill_asks_and_no_longer_says_dont_repeat(self):
        body = skills.SKILLS["needs-user"]
        self.assertIn("--question", body)
        self.assertIn("Ask it; don't list it", body)
        self.assertNotIn("Don't repeat the\n  record in your own replies", body)


if __name__ == "__main__":
    unittest.main()
