"""A graceful stop ends one window, never the work (Emma, 2026-11-10).

A session wrote a graceful stop into its INTENT.md as "resume only on Emma's
say-so"; the generated CLAUDE.md and the autonomous-loop skill now say it is
not a standing order. These tests keep that wording from dropping out.
"""
import unittest

from cleanvibe import templates
from cleanvibe.skills import SKILLS


class GracefulStopTests(unittest.TestCase):
    def test_v2_claude_md_says_graceful_stop_is_one_window(self):
        md = templates.v2_rules_md()  # the same for every project since the RULES.md split
        self.assertIn("A graceful stop stops this window, not the work", md)
        self.assertIn("Never write it into `INTENT.md`", md)

    def test_autonomous_loop_skill_says_graceful_stop_is_not_standing(self):
        body = SKILLS["autonomous-loop"]
        self.assertIn("A graceful stop ends this window only", body)
        self.assertIn("not a standing order", body)

    def test_a_stopped_session_saves_late_messages_and_starts_nothing(self):
        # Emma, 2026-12-26: messages kept reaching a stopped session.
        steps = SKILLS["session-procedures"]
        for text in ("A message reaches a stopped session", "word for word",
                     "Commit only `queue.md`", "Reply to the sender once",
                     "don't start the loop again"):
            self.assertIn(text, steps)
        self.assertIn("message never restarts its loop", SKILLS["autonomous-loop"])
        self.assertIn("A stopped session that gets another session's message",
                      templates.v2_rules_md())


if __name__ == "__main__":
    unittest.main()
