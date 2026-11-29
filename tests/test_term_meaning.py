"""The user's repeated terms name real things (Emma, 2026-11-28/29, NE-20 in
cleanvibe-commercial): the rule ships in RULES.md, the done-check in
queue-driven-workflow, and every new project gets docs/terms.md."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

os.environ.setdefault("CLEANVIBE_CLAUDE_CONFIG", os.path.join(
    tempfile.mkdtemp(prefix="cleanvibe-tests-"), ".claude.json"))

from cleanvibe import project, skills, templates  # noqa: E402


class TermMeaning(unittest.TestCase):
    def test_rule_ships_in_rules_md(self):
        rules = templates.v2_rules_md()
        self.assertIn("The user's repeated terms name real things", rules)
        self.assertIn("a side script\n  or copy beside it is not done", rules)
        self.assertIn("docs/terms.md", rules)

    def test_queue_skill_checks_the_named_thing_before_deleting(self):
        body = skills.SKILLS["queue-driven-workflow"]
        self.assertIn("Before deleting an item that uses one of the user's own terms", body)
        self.assertIn("NEEDS-INVESTIGATION", body)

    def test_new_project_gets_terms_md(self):
        proj = Path(tempfile.mkdtemp()) / "tea-notes"
        with redirect_stdout(io.StringIO()):
            project.new_project(proj, no_claude=True)
        terms = (proj / "docs" / "terms.md").read_text(encoding="utf-8")
        self.assertIn("| Term | What it names here | Where |", terms)


if __name__ == "__main__":
    unittest.main()
