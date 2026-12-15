"""The shipped presence check (.claude/scripts/presence.py, since 2.0.18)."""
import importlib.util
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cleanvibe import templates


def load(root):
    scripts = root / ".claude" / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    path = scripts / "presence.py"
    path.write_text(templates.PRESENCE_PY, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("presence_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def user(text, when, **extra):
    entry = {"type": "user", "timestamp": when.isoformat().replace("+00:00", "Z"),
             "message": {"role": "user", "content": text}}
    entry.update(extra)
    return json.dumps(entry)


class PresenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sessions").mkdir()
        # Never read the real machine config (~/.cleanvibe/config.json).
        self.home = self.root / "cv-home"
        self._old_home = os.environ.get("CLEANVIBE_HOME")
        os.environ["CLEANVIBE_HOME"] = str(self.home)
        # Never read the real live transcripts (~/.claude/projects).
        self._old_cfg = os.environ.get("CLAUDE_CONFIG_DIR")
        os.environ["CLAUDE_CONFIG_DIR"] = str(self.root / "claude-home")
        self.mod = load(self.root)
        self.now = datetime(2026, 11, 28, 23, 0, tzinfo=timezone.utc)

    def tearDown(self):
        if self._old_home is None:
            os.environ.pop("CLEANVIBE_HOME", None)
        else:
            os.environ["CLEANVIBE_HOME"] = self._old_home
        if self._old_cfg is None:
            os.environ.pop("CLAUDE_CONFIG_DIR", None)
        else:
            os.environ["CLAUDE_CONFIG_DIR"] = self._old_cfg
        self.tmp.cleanup()

    def write_session(self, *lines):
        (self.root / "sessions" / "s.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_recent_own_message_is_in_chat(self):
        self.write_session(user("Yes, release it", self.now - timedelta(minutes=10)))
        p = self.mod.presence(self.root, self.now)
        self.assertTrue(p["in_chat"])
        self.assertEqual(p["minutes_since_message"], 10)
        self.assertIn("only talk", self.mod.line(p))

    def test_crons_relays_and_meta_do_not_count(self):
        self.write_session(
            user("Yes", self.now - timedelta(minutes=50)),
            user("[cleanvibe cron] Commit and push", self.now - timedelta(minutes=2)),
            user("Another Claude session sent a message:\n<cross-session-message>", self.now - timedelta(minutes=3)),
            user("<task-notification>done</task-notification>", self.now - timedelta(minutes=4)),
            user("Tool loaded.", self.now - timedelta(minutes=5)),
            user("hidden", self.now - timedelta(minutes=1), isMeta=True),
            json.dumps({"type": "user", "timestamp": self.now.isoformat(),
                        "message": {"content": [{"type": "tool_result", "content": "x"}]}}),
        )
        p = self.mod.presence(self.root, self.now)
        self.assertFalse(p["in_chat"])
        self.assertEqual(p["minutes_since_message"], 50)

    def test_message_under_queued_cron_prompts_counts(self):
        # 2026-11-28 20:14: the user's message arrived in the same turn as
        # several queued cron prompts, and the merged entry was meta.
        cron = "[cleanvibe cron] Commit and push any and all changes. Then work the FIRST item in queue.md."
        self.write_session(
            user("Yes", self.now - timedelta(minutes=50)),
            user("\n".join([cron, cron, cron, "Here is a review on my limit hitting chat message. Execute on it."]),
                 self.now - timedelta(minutes=4), isMeta=True),
        )
        p = self.mod.presence(self.root, self.now)
        self.assertTrue(p["in_chat"])
        self.assertEqual(p["minutes_since_message"], 4)

    def test_queued_cron_prompts_alone_still_do_not_count(self):
        cron = "[cleanvibe cron] Commit and push any and all changes."
        self.write_session(
            user("Yes", self.now - timedelta(minutes=50)),
            user("\n".join([cron, "", cron]), self.now - timedelta(minutes=2), isMeta=True),
            user("\n".join([cron, "<system-reminder>x</system-reminder>"]), self.now - timedelta(minutes=1)),
        )
        p = self.mod.presence(self.root, self.now)
        self.assertFalse(p["in_chat"])
        self.assertEqual(p["minutes_since_message"], 50)

    def write_live(self, *lines):
        import re
        folder = (self.root / "claude-home" / "projects"
                  / re.sub(r"[^A-Za-z0-9]", "-", str(self.root.resolve())))
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "live.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_live_transcript_counts_before_it_is_saved(self):
        # 2026-12-14 15:46: the opening message was the user's, but the
        # session was not yet in sessions/, so it said "not in the chat".
        self.write_session(user("Yes", self.now - timedelta(minutes=50)))
        self.write_live(user("Look at the queue", self.now - timedelta(minutes=1)))
        p = self.mod.presence(self.root, self.now)
        self.assertTrue(p["in_chat"])
        self.assertEqual(p["minutes_since_message"], 1)

    def test_opening_message_counts_whoever_sent_it(self):
        # "a session only starts because I have turned it on" (2026-12-14)
        self.write_live(
            user("Another Claude session sent a message:\n<cross-session-message>", self.now - timedelta(minutes=3)),
            user("[cleanvibe cron] Commit and push", self.now - timedelta(minutes=1)),
        )
        p = self.mod.presence(self.root, self.now)
        self.assertTrue(p["in_chat"])
        self.assertEqual(p["minutes_since_message"], 3)

    def test_no_messages(self):
        p = self.mod.presence(self.root, self.now)
        self.assertFalse(p["in_chat"])
        self.assertIn("no message yet", self.mod.line(p))

    def test_location_from_configured_log(self):
        log = self.root / "where.log"
        log.write_text("2026-11-28T01:44:00-07:00 home-exit\n2026-11-28T02:31:00-07:00 home-enter\n",
                       encoding="utf-8")
        (self.root / ".cleanvibe.json").write_text(json.dumps({"location_log": str(log)}), encoding="utf-8")
        p = self.mod.presence(self.root, self.now)
        self.assertEqual(p["location"], "home")
        self.assertIsNotNone(p["location_since"])
        self.assertTrue(self.mod.line(p).startswith("home since "))

    def test_location_from_the_machine_setting(self):
        # Emma, 2026-12-04: every session checks where she is, not only the
        # one project whose marker names the log.
        log = self.root / "where.log"
        log.write_text("2026-11-28T02:31:00-07:00 home-exit"+chr(10), encoding="utf-8")
        self.home.mkdir()
        (self.home / "config.json").write_text(json.dumps({"location_log": str(log)}),
                                               encoding="utf-8")
        (self.root / ".cleanvibe.json").write_text("{}", encoding="utf-8")
        p = self.mod.presence(self.root, self.now)
        self.assertEqual(p["location"], "away")
        self.assertTrue(self.mod.line(p).startswith("away since "))

    def test_location_unknown_without_config(self):
        (self.root / ".cleanvibe.json").write_text("{}", encoding="utf-8")
        p = self.mod.presence(self.root, self.now)
        self.assertEqual(p["location"], "unknown")
        self.assertTrue(self.mod.line(p).startswith("location unknown"))


class PresenceIsWiredIn(unittest.TestCase):
    def test_rules_and_loop_prompt_use_it(self):
        from cleanvibe import skills
        rules = templates.v2_rules_md()
        self.assertIn("Their presence comes first", rules)
        self.assertIn("python .claude/scripts/presence.py", rules)
        loop = skills.SKILLS["autonomous-loop"]
        self.assertIn("[cleanvibe cron] First run python .claude/scripts/presence.py", loop)
        self.assertIn("do nothing else", loop)

    def test_whereabouts_first_and_firm_notes(self):
        # Emma, 2026-12-04 (via pc-manager): whereabouts first in every session;
        # notes keep only firm things, never used-up items.
        rules = templates.v2_rules_md()
        self.assertIn("as the first action of every session and", rules)
        self.assertIn("Notes keep only firm things", rules)
        resume = templates.v2_resume_prompt("C:/x/y")
        self.assertTrue(resume.split(". ", 1)[1].startswith(
            "First run python .claude/scripts/presence.py"))
        self.assertIn("checking live the status of anything waiting", resume)


if __name__ == "__main__":
    unittest.main()
