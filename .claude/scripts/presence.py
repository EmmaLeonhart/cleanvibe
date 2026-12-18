"""Where is the user, and are they in the chat? (shipped by cleanvibe)

CleanVibe manages the user's presence, not only a queue (Emma, 2026-11-28:
"It's about managing the resources of my presence or absence"). Two things
decide what a session may do:

  chat      the user is in the chat from the moment they write, and stays
            in while they keep answering the session's replies; they have
            left once the session's latest reply to them has gone
            unanswered for longer than their usual reply gap (the 95th
            percentile of their own gaps in this project, kept between
            REPLY_FLOOR and REPLY_CEILING minutes), or at once on a
            home-exit (Emma, 2026-12-10: a fixed 30 minutes silenced a
            session for half an hour after one "yes", and counted a
            31-minute pause in a long conversation as leaving). While
            in the chat: only talk with them (no write-ups, lookups or
            commits). Read
            from the saved sessions/*.jsonl and from Claude Code's live
            transcripts, so the current session counts before it is saved
            (2026-12-14: a session reported "not in the chat" while Emma
            was writing to it). A session's opening message counts as
            theirs, whoever's launcher sent it: "a session only starts
            because I have turned it on" (Emma, 2026-12-14).
  location  home or away, from a log of home-enter/home-exit lines, if the
            project names one in .cleanvibe.json ("location_log") or the
            machine does (~/.cleanvibe/config.json, `cleanvibe config
            location_log PATH`). Work that needs them at the computer goes
            in front of them when home.

    python .claude/scripts/presence.py          # one line
    python .claude/scripts/presence.py --json

Exit 0 always; "unknown" when something can't be read.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Measured on 2026-12-16 from 11,374 of Emma's replies in 796 saved
# sessions: median 1.1 min, 89% within 10, 95.5% within 20, 98% within 30.
# Twice the median (2 min) would call her gone while half her replies are
# still coming, so the limit is the 95th percentile, floored and capped.
REPLY_FLOOR = 10
REPLY_CEILING = 30
REPLY_DEFAULT = 20   # until a project holds MIN_GAPS of their replies
MIN_GAPS = 30
# Prompts that start someone else's turn: the session's replies after one
# of these are not replies to the user.
_TURN_STARTS = (
    "[cleanvibe",
    "[pause check]",
    "Another Claude session sent a message",
    "<task-notification",
    "<scheduled-task",
)
_NOT_USER = (
    "[cleanvibe",
    "[pause check]",
    "This is the first ever session in a new project",
    "This is a new session in an existing cleanvibe project",
    "Another Claude session sent a message",
    "Tool loaded.",
)


def _blocks_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content
                         if isinstance(b, dict) and b.get("type") == "text")
    return ""


def _own_text(text):
    """The user's own words in a message, with cleanvibe's prompts dropped."""
    kept = [ln for ln in text.splitlines() if not ln.strip().startswith(_NOT_USER)]
    own = "\n".join(kept).strip()
    return "" if own.startswith("<") else own


def _when(value):
    try:
        when = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)


LIVE_HOURS = 24


def _live_transcripts(root):
    """Claude Code's own transcripts for this project, changed in LIVE_HOURS.

    The Stop hook copies a session into sessions/ only after its first
    turn, so the session being started is missing there; Claude Code
    writes its transcript as it goes, under projects/<project path with
    every other character than a letter or digit made '-'>.
    """
    import os
    import re
    import time
    base = os.environ.get("CLAUDE_CONFIG_DIR")
    base = Path(base) if base else Path.home() / ".claude"
    folder = base / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root.resolve()))
    cutoff = time.time() - LIVE_HOURS * 3600
    try:
        return [p for p in folder.glob("*.jsonl") if p.stat().st_mtime >= cutoff]
    except OSError:
        return []


def scan(root=ROOT):
    """(last own message, the session's latest reply to it, reply gaps).

    Reads the saved sessions/*.jsonl and the live transcripts. The first
    user entry of each session counts whatever it says (the session start).
    The reply is the newest assistant entry after that message, before a
    prompt that starts someone else's turn (a cron, another session).
    A gap is minutes from the session's last entry to the user's answer.
    """
    last = reply = None
    gaps = []
    logs = sorted((root / "sessions").glob("*.jsonl")) + _live_transcripts(root)
    for log in logs:
        try:
            lines = log.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        opening = True
        mine = mine_reply = prev = None
        listening = False
        for line in lines:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if not isinstance(entry, dict):
                continue
            when = _when(entry.get("timestamp"))
            if entry.get("type") == "assistant":
                if when:
                    prev = when
                    if listening:
                        mine_reply = when
                continue
            if entry.get("type") != "user":
                continue
            first = opening and not entry.get("isMeta")
            if first:
                opening = False
            else:
                text = _blocks_text((entry.get("message") or {}).get("content")).strip()
                if text.startswith(_TURN_STARTS) and not _own_text(text):
                    listening = False
                # A turn can carry queued cron prompts and the user's own
                # message together (2026-11-28 20:14), and the whole entry is
                # then marked isMeta. So meta entries count only when they
                # start with a cron prompt, and only for what is left once
                # those lines are dropped.
                if entry.get("isMeta") and not text.startswith("[cleanvibe"):
                    continue
                if not _own_text(text):
                    continue
            if when is None:
                continue
            if prev is not None and not first:
                gaps.append((when - prev).total_seconds() / 60)
            prev = None
            mine, mine_reply, listening = when, None, True
        if mine and (last is None or mine > last):
            last, reply = mine, mine_reply
    return last, reply, gaps


def last_message(root=ROOT):
    """Time of the user's last own message, or None."""
    return scan(root)[0]


def reply_limit(gaps):
    """Minutes a reply may go unanswered before the user counts as gone."""
    if len(gaps) < MIN_GAPS:
        return REPLY_DEFAULT
    ordered = sorted(gaps)
    p95 = ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))]
    return int(min(REPLY_CEILING, max(REPLY_FLOOR, round(p95))))


def _location_log(root):
    """The project's location_log, else the machine's (cleanvibe config)."""
    import os
    places = [root / ".cleanvibe.json"]
    home = os.environ.get("CLEANVIBE_HOME")
    places.append((Path(home) if home else Path.home() / ".cleanvibe") / "config.json")
    for place in places:
        try:
            value = json.loads(place.read_text(encoding="utf-8")).get("location_log")
        except (OSError, ValueError, AttributeError):
            continue
        if value:
            return Path(str(value)).expanduser()
    return None


def location(root=ROOT):
    """("home" | "away" | "unknown", since-datetime or None)."""
    log = _location_log(root)
    if log is None:
        return "unknown", None
    try:
        lines = [ln.split() for ln in log.read_text(encoding="utf-8").splitlines() if ln.strip()]
    except (OSError, ValueError):
        return "unknown", None
    for parts in reversed(lines):
        if len(parts) >= 2 and parts[1] in ("home-enter", "home-exit"):
            return ("home" if parts[1] == "home-enter" else "away"), _when(parts[0])
    return "unknown", None


def presence(root=ROOT, now=None):
    now = now or datetime.now(timezone.utc)
    last, reply, gaps = scan(root)
    limit = reply_limit(gaps)
    minutes = None if last is None else int((now - last).total_seconds() // 60)
    # Waiting since the session's latest reply to them, or since their own
    # message while the session has not answered yet.
    waiting = None if last is None else int((now - (reply or last)).total_seconds() // 60)
    where, since = location(root)
    left_home = where == "away" and since is not None and last is not None and since > last
    return {
        "in_chat": waiting is not None and waiting < limit and not left_home,
        "last_message": last.astimezone().strftime("%Y-%m-%d %H:%M") if last else None,
        "minutes_since_message": minutes,
        "minutes_since_reply": None if reply is None else int((now - reply).total_seconds() // 60),
        "reply_limit": limit,
        "left_home": left_home,
        "location": where,
        "location_since": since.astimezone().strftime("%Y-%m-%d %H:%M") if since else None,
    }


def line(p):
    where = p["location"]
    loc = f"{where} since {p['location_since']}" if p["location_since"] else f"location {where}"
    if p["last_message"] is None:
        return f"{loc}; not in the chat (no message yet)"
    said = f"last message {p['last_message']}, {p['minutes_since_message']} min ago"
    if p["minutes_since_reply"] is not None:
        said += f"; replied to {p['minutes_since_reply']} min ago"
    said += f"; they answer within {p['reply_limit']} min"
    if p["in_chat"]:
        return f"{loc}; in the chat ({said}): only talk with them"
    if p["left_home"]:
        return f"{loc}; not in the chat ({said}; left home since)"
    return f"{loc}; not in the chat ({said})"


def main(argv):
    p = presence()
    print(json.dumps(p) if "--json" in argv else line(p))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
