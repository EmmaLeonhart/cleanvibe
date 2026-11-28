"""Where is the user, and are they in the chat? (shipped by cleanvibe)

CleanVibe manages the user's presence, not only a queue (Emma, 2026-11-28:
"It's about managing the resources of my presence or absence"). Two things
decide what a session may do:

  chat      the user wrote in this project within the last CHAT_MINUTES:
            only talk with them (no write-ups, lookups or commits).
  location  home or away, from a log of home-enter/home-exit lines, if the
            project names one in .cleanvibe.json ("location_log"). Work that
            needs them at the computer goes in front of them when home.

    python .claude/scripts/presence.py          # one line
    python .claude/scripts/presence.py --json

Exit 0 always; "unknown" when something can't be read.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHAT_MINUTES = 30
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


def _when(value):
    try:
        when = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)


def last_message(root=ROOT):
    """Time of the user's last own message in sessions/*.jsonl, or None."""
    last = None
    for log in sorted((root / "sessions").glob("*.jsonl")):
        try:
            lines = log.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for line in lines:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if not isinstance(entry, dict) or entry.get("type") != "user" or entry.get("isMeta"):
                continue
            text = _blocks_text((entry.get("message") or {}).get("content")).strip()
            if not text or text.startswith("<") or text.startswith(_NOT_USER):
                continue
            when = _when(entry.get("timestamp"))
            if when and (last is None or when > last):
                last = when
    return last


def location(root=ROOT):
    """("home" | "away" | "unknown", since-datetime or None)."""
    try:
        marker = json.loads((root / ".cleanvibe.json").read_text(encoding="utf-8"))
        log = Path(str(marker["location_log"])).expanduser()
        lines = [ln.split() for ln in log.read_text(encoding="utf-8").splitlines() if ln.strip()]
    except (OSError, ValueError, KeyError, TypeError):
        return "unknown", None
    for parts in reversed(lines):
        if len(parts) >= 2 and parts[1] in ("home-enter", "home-exit"):
            return ("home" if parts[1] == "home-enter" else "away"), _when(parts[0])
    return "unknown", None


def presence(root=ROOT, now=None):
    now = now or datetime.now(timezone.utc)
    last = last_message(root)
    minutes = None if last is None else int((now - last).total_seconds() // 60)
    where, since = location(root)
    return {
        "in_chat": minutes is not None and minutes < CHAT_MINUTES,
        "last_message": last.astimezone().strftime("%Y-%m-%d %H:%M") if last else None,
        "minutes_since_message": minutes,
        "location": where,
        "location_since": since.astimezone().strftime("%Y-%m-%d %H:%M") if since else None,
    }


def line(p):
    where = p["location"]
    loc = f"{where} since {p['location_since']}" if p["location_since"] else f"location {where}"
    if p["last_message"] is None:
        chat = "not in the chat (no message yet)"
    elif p["in_chat"]:
        chat = (f"in the chat (last message {p['last_message']}, "
                f"{p['minutes_since_message']} min ago): only talk with them")
    else:
        chat = f"not in the chat (last message {p['last_message']}, {p['minutes_since_message']} min ago)"
    return f"{loc}; {chat}"


def main(argv):
    p = presence()
    print(json.dumps(p) if "--json" in argv else line(p))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
