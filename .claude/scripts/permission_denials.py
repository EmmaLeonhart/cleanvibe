"""Log every refused tool call to PERMISSION-DENIALS.md.

Shipped by cleanvibe. A refused step did not happen; this log keeps it from
being mistaken for a done one. It reads this project's session transcripts
(sessions/*.jsonl) and lists each tool call that was refused:

  classifier  denied by Claude Code's auto-mode permission check
  declined    turned down at a permission prompt ("doesn't want to proceed")

newest first, with whether a later call doing the same thing succeeded
(`retried OK`, a guess from the first words of the command) or not
(`NOT retried`). The Stop hook runs it after every response; only transcripts
that changed are read again (the cache lives in .git/, never committed).

    python .claude/scripts/permission_denials.py           # refresh the log
    python .claude/scripts/permission_denials.py --open    # print the NOT retried ones
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "PERMISSION-DENIALS.md"
# Inside .git/ so it is never committed; a temp file when .git is not a folder.
CACHE = ((ROOT / ".git") if (ROOT / ".git").is_dir() else Path(__import__("tempfile").gettempdir())
         ) / ("cleanvibe-permission-denials-"
              + __import__("hashlib").md5(str(ROOT).encode()).hexdigest()[:10] + "-v2.json")
MARKERS = {
    "classifier": "Permission for this action was denied by the Claude Code auto mode classifier",
    "declined": "doesn't want to proceed with this tool use",
}


def _text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(c.get("text", "") for c in content if isinstance(c, dict))
    return ""


def _summary(inp):
    for key in ("command", "url", "file_path", "query", "to", "action", "cron", "id"):
        if inp.get(key):
            value = str(inp[key])
            break
    else:
        value = json.dumps(inp, ensure_ascii=False)
    value = " ".join(value.split())
    return value[:200] + ("..." if len(value) > 200 else "")


_SEP = re.compile(r"&&|\|\||;|\|")


def _keys(summary):
    """The first four words of each step of a chain (`a && b; c | d`),
    leaving out `cd ...` steps."""
    out = []
    for part in _SEP.split(summary):
        words = part.split()
        if words and words[0] != "cd":
            out.append(" ".join(words[:4]))
    return out


def _key(summary):
    """The first four words of the first step that is not a `cd`."""
    keys = _keys(summary)
    return keys[0] if keys else " ".join(summary.split()[:4])


def _reason(kind, text):
    if kind == "classifier" and "Reason:" in text:
        return text.split("Reason:", 1)[1].split("]", 1)[0].strip(" [")
    if kind == "declined" and "the user said:" in text:
        said = text.split("the user said:", 1)[1].strip().splitlines()
        return ("user said: " + said[0][:120]) if said else ""
    return ""


def scan_file(path):
    """(denials, successes) in one transcript, as plain lists for the cache."""
    uses, denials, ok = {}, [], []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        content = (d.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        when = d.get("timestamp", "")
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                uses[block.get("id", "")] = (block.get("name", "?"), block.get("input") or {})
            elif block.get("type") == "tool_result" and when:
                text = _text(block.get("content"))
                # Only error results: a successful call whose OUTPUT quotes the
                # refusal wording (a grep through transcripts) is not a refusal.
                kind = (next((k for k, m in MARKERS.items() if m in text), None)
                        if block.get("is_error") else None)
                name, inp = uses.get(block.get("tool_use_id", ""), ("?", {}))
                if kind:
                    denials.append([when, path.stem, name, _summary(inp), kind, _reason(kind, text)])
                elif not block.get("is_error"):
                    ok.append([when, name, _keys(_summary(inp))])
    return denials, ok


def collect(root=ROOT, cache_path=CACHE):
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    fresh = {}
    for f in sorted((root / "sessions").glob("*.jsonl")):
        st = f.stat()
        sig = [st.st_size, int(st.st_mtime)]
        hit = cache.get(f.name)
        if hit and hit.get("sig") == sig:
            fresh[f.name] = hit
        else:
            denials, ok = scan_file(f)
            fresh[f.name] = {"sig": sig, "denials": denials, "ok": ok}
    try:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(fresh), encoding="utf-8")
    except OSError:
        pass
    denials = [d for v in fresh.values() for d in v["denials"]]
    ok = [o for v in fresh.values() for o in v["ok"]]
    out = []
    for when, session, tool, what, kind, reason in denials:
        key = _key(what)
        # Any step of a later chain counts: a release refused alone is often done
        # a minute later as `cd ... && git ... && gh release create ...`.
        later = sorted(t for t, n, k in ok if n == tool and key in k and t > when)
        out.append({"when": when, "session": session, "tool": tool, "what": what,
                    "kind": kind, "reason": reason, "retried": later[0] if later else ""})
    return sorted(out, key=lambda d: d["when"], reverse=True)


def _local(ts):
    try:
        return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return ts


def render(name, denials):
    lines = [f"# Refused tool calls: {name}", "",
             "Written by `.claude/scripts/permission_denials.py` after every response.",
             "A refused step did NOT happen. `retried OK` means a later call doing the",
             "same thing (by its first words) succeeded; check it. Newest first.", ""]
    if not denials:
        lines.append("None found.")
    for d in denials:
        tail = f"retried OK {_local(d['retried'])}" if d["retried"] else "NOT retried"
        lines.append(f"- **{_local(d['when'])}** {d['kind']} ({d['tool']}); {tail}: `{d['what']}`"
                     + (f" ({d['reason']})" if d["reason"] else ""))
    return "\n".join(lines) + "\n"


def main(argv):
    denials = collect()
    if not denials and not OUT.exists():
        return 0  # nothing refused yet: don't add an empty file
    # Path.write_text(newline=) is 3.10+; open() takes newline on 3.9.
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(ROOT.name, denials))
    if "--open" in argv:
        for d in denials:
            if not d["retried"]:
                print(f"{_local(d['when'])} {d['kind']} {d['tool']}: {d['what']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
