"""The conversation-mode flag (Emma, 2026-12-02): with .claude/MODE set to
"conversation", the UserPromptSubmit hook blocks work-loop ticks, so they
never reach the model, and lets the mode checks and her own prompts through.
"""

import json
import unittest

from tests.test_intent_staleness import _new, _run_hook

LOOP = "[cleanvibe cron] First run python .claude/scripts/presence.py."


def _mode(proj, value):
    (proj / ".claude" / "MODE").write_text(value + "\n", encoding="utf-8")


def _blocked(result):
    try:
        return json.loads(result.stdout.strip().splitlines()[-1]).get("decision") == "block"
    except (ValueError, IndexError):
        return False


class ConversationModeTests(unittest.TestCase):
    def test_conversation_blocks_loop_tick(self):
        proj = _new()
        _mode(proj, "conversation")
        r = _run_hook(proj, LOOP)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(_blocked(r))

    def test_work_mode_lets_tick_through(self):
        proj = _new()
        _mode(proj, "work")
        self.assertFalse(_blocked(_run_hook(proj, LOOP)))

    def test_no_mode_file_lets_tick_through(self):
        self.assertFalse(_blocked(_run_hook(_new(), LOOP)))

    def test_mode_checks_are_exempt(self):
        proj = _new()
        _mode(proj, "conversation")
        for p in ("[cleanvibe cron] Thirty-minute intake: follow ...",
                  "[cleanvibe cron] Mode check: follow ...",
                  "[cleanvibe cron] Conversation check: follow ..."):
            self.assertFalse(_blocked(_run_hook(proj, p)), p)

    def test_user_prompt_never_blocked(self):
        proj = _new()
        _mode(proj, "conversation")
        self.assertFalse(_blocked(_run_hook(proj, "hello, what is going on?")))


if __name__ == "__main__":
    unittest.main()
