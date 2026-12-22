"""wiki/ is its own directory in every new project (Emma, 2026-12-22):
knowledge is kept apart from output. Older projects are not converted."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cleanvibe import project, templates


class WikiTests(unittest.TestCase):
    def test_new_projects_have_it_and_refresh_adds_none(self):
        proj = Path(tempfile.mkdtemp()) / "tea-notes"
        with redirect_stdout(io.StringIO()):
            project.new_project(proj, no_claude=True)
        index = proj / "wiki" / "index.md"
        self.assertEqual(index.read_text(encoding="utf-8"), templates.WIKI_INDEX_MD)
        index.unlink()
        project.refresh_project(proj)
        self.assertFalse(index.exists())

    def test_rules_keep_knowledge_apart_from_output(self):
        md = templates.v2_rules_md()
        self.assertIn("## The wiki", md)
        self.assertIn("Never cite the project's own output as a source", md)


if __name__ == "__main__":
    unittest.main()
