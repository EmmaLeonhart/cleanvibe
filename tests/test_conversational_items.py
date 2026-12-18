"""Conversational items (Emma, 2026-12-17): needs records of kind "conversation".

An item talked through with the user, not finished alone. needs.py accepts the
kind, always gives it `attention`, refuses `body` for it, and lists by kind; the
shipped rules and the needs-user skill say what the loop may and may not do.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import types
import unittest
from pathlib import Path

from cleanvibe import skills, templates


def _load_needs():
    name = "needs_under_test"
    mod = types.ModuleType(name)
    mod.__file__ = str(Path(tempfile.gettempdir()) / "x" / ".claude" / "scripts" / "needs.py")
    sys.modules[name] = mod  # dataclasses look the module up while building Record
    exec(compile(templates.NEEDS_PY, "needs.py", "exec"), mod.__dict__)
    return mod


class ConversationKindTests(unittest.TestCase):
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

    def test_add_conversation_defaults_to_attention(self):
        code, out, _ = self.run_cli(
            "add", "--kind", "conversation", "--title", "Talk through the review",
            "--question", "Can we go over the review now?", "--do", "Go over the findings.", "--blocks", "Any new rule.", "--where", "in the chat")
        self.assertEqual(code, 0, out)
        text = self.path.read_text(encoding="utf-8")
        self.assertIn("- **kind:** conversation", text)
        self.assertIn("- **needs:** attention", text)
        self.assertEqual(self.run_cli("check")[0], 0)

    def test_conversation_refuses_body(self):
        code, _, err = self.run_cli(
            "add", "--kind", "conversation", "--needs", "body", "--title", "T",
            "--do", "D", "--blocks", "B", "--where", "W")
        self.assertEqual(code, 2)
        self.assertIn("attention", err)
        self.assertFalse(self.path.exists())

    def test_hand_written_conversation_without_needs_fails_check(self):
        self.path.write_text(
            "# Needs you\n\n## NE-1: T\n- **kind:** conversation\n- **do:** D\n"
            "- **blocks:** B\n- **where:** W\n- **raised:** 2026-12-17\n- **status:** open\n",
            encoding="utf-8")
        self.assertEqual(self.run_cli("check")[0], 2)

    def test_other_kinds_still_need_the_needs_flag(self):
        code, _, err = self.run_cli(
            "add", "--kind", "action", "--title", "T", "--do", "D", "--blocks", "B", "--where", "W")
        self.assertEqual(code, 2)
        self.assertIn("--needs", err)

    def test_list_by_kind(self):
        self.run_cli("add", "--kind", "action", "--needs", "body", "--title", "Log in",
                     "--do", "D", "--blocks", "B", "--where", "at the PC")
        self.run_cli("add", "--kind", "conversation", "--title", "Talk it over",
                     "--question", "Q?", "--do", "D", "--blocks", "B", "--where", "in the chat")
        code, out, _ = self.run_cli("list", "--kind", "conversation")
        self.assertEqual(code, 0)
        self.assertIn("Talk it over", out)
        self.assertNotIn("Log in", out)


class ConversationTextTests(unittest.TestCase):
    def test_rules_define_conversational_items(self):
        rules = templates.v2_rules_md()
        self.assertIn("A conversational item is talked through with the user", rules)
        self.assertIn("--kind\n  conversation", rules)

    def test_needs_user_skill_describes_the_kind(self):
        body = skills.SKILLS["needs-user"]
        self.assertIn("a **conversation**", body)
        self.assertIn("--kind conversation", body)


if __name__ == "__main__":
    unittest.main()
