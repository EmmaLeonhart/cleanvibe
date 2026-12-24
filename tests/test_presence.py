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


def asst(when, text="done"):
    return json.dumps({"type": "assistant", "timestamp": when.isoformat().replace("+00:00", "Z"),
                       "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}})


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

    # Emma, 2026-12-10: in the chat from the moment she writes, while she
    # keeps answering; gone once the latest reply waits past her usual gap.
    def test_a_workers_opening_is_not_the_user(self):
        # Emma, 2026-12-23: opening a worker is "putting them to work".
        opening = [user("Work through the queue", self.now - timedelta(minutes=3)),
                   asst(self.now - timedelta(minutes=2))]
        role = self.root / ".claude" / "ROLE"
        for word, there in (("worker", False), ("task", False), ("manager", True),
                            ("servant", True), ("undecided 1798092805", True)):
            with self.subTest(role=word):
                role.write_text(word + "\n", encoding="utf-8")
                self.write_session(*opening)
                self.assertEqual(self.mod.presence(self.root, self.now)["in_chat"], there)
        role.write_text("worker\n", encoding="utf-8")
        self.write_session(*opening, user("Try the other file", self.now - timedelta(minutes=1)))
        p = self.mod.presence(self.root, self.now)
        self.assertTrue(p["in_chat"])
        self.assertEqual(p["minutes_since_message"], 1)

    def test_unanswered_reply_past_the_limit_means_left(self):
        self.write_session(
            user("Yes", self.now - timedelta(minutes=40)),
            asst(self.now - timedelta(minutes=39)),
        )
        p = self.mod.presence(self.root, self.now)
        self.assertFalse(p["in_chat"])
        self.assertEqual(p["minutes_since_reply"], 39)
        self.assertEqual(p["reply_limit"], self.mod.REPLY_DEFAULT)

    def test_long_conversation_stays_in_chat_past_thirty_minutes(self):
        # The session worked on her message for 45 minutes and replied
        # 5 minutes ago: she is still in, though she wrote 50 minutes ago.
        self.write_session(
            user("Build it", self.now - timedelta(minutes=50)),
            asst(self.now - timedelta(minutes=30)),
            asst(self.now - timedelta(minutes=5)),
        )
        p = self.mod.presence(self.root, self.now)
        self.assertTrue(p["in_chat"])
        self.assertIn("replied to 5 min ago", self.mod.line(p))

    def test_cron_tick_replies_do_not_keep_her_in(self):
        self.write_session(
            user("Yes", self.now - timedelta(minutes=40)),
            asst(self.now - timedelta(minutes=39)),
            user("[cleanvibe cron] Commit and push", self.now - timedelta(minutes=3)),
            asst(self.now - timedelta(minutes=1)),
        )
        p = self.mod.presence(self.root, self.now)
        self.assertFalse(p["in_chat"])
        self.assertEqual(p["minutes_since_reply"], 39)

    def test_home_exit_after_her_message_ends_it(self):
        self.write_session(
            user("Yes", self.now - timedelta(minutes=5)),
            asst(self.now - timedelta(minutes=4)),
        )
        log = self.root / "where.log"
        log.write_text((self.now - timedelta(minutes=2)).isoformat() + " home-exit\n", encoding="utf-8")
        (self.root / ".cleanvibe.json").write_text(json.dumps({"location_log": str(log)}), encoding="utf-8")
        p = self.mod.presence(self.root, self.now)
        self.assertFalse(p["in_chat"])
        self.assertIn("left home", self.mod.line(p))

    def test_limit_comes_from_her_own_reply_gaps(self):
        lines = []
        t = self.now - timedelta(days=1)
        for i in range(40):
            lines.append(user("first" if i == 0 else "ok", t))
            t += timedelta(minutes=1)
            lines.append(asst(t))
            t += timedelta(minutes=14 if i % 10 == 9 else 2)
        self.write_session(*lines)
        _, _, gaps = self.mod.scan(self.root)
        self.assertEqual(len(gaps), 39)
        self.assertEqual(self.mod.reply_limit(gaps), 14)
        self.assertEqual(self.mod.reply_limit([1.0] * 50), self.mod.REPLY_FLOOR)
        self.assertEqual(self.mod.reply_limit([90.0] * 50), self.mod.REPLY_CEILING)
        self.assertEqual(self.mod.reply_limit([1.0] * 5), self.mod.REPLY_DEFAULT)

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
