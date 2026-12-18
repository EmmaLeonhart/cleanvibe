"""Add, list and update records in a project's needs file (NEEDS-USER.md).

One record per thing only the user can do (kind, do, blocks, where, raised,
status); see the needs-user skill. A record of kind "conversation" is an item
to talk through with the user, not to finish alone: it always needs their
attention, and only that conversation closes it. Sessions use this tool instead of
hand-editing the file, so every record stays parseable by whatever collects
them (a PC manager). The file sits at the project root; its name comes from
"needs_file" in .cleanvibe.json, default NEEDS-USER.md. Written by cleanvibe
and replaced by `cleanvibe refresh`.

    python .claude/scripts/needs.py add --title T --kind action --needs body --do D --blocks B --where W [--question Q] [--default X] [--file F]
    python .claude/scripts/needs.py add --title T --kind decision --needs attention --question Q --do D --blocks B --where W --default X [--file F]
    python .claude/scripts/needs.py add --title T --kind conversation --question Q --do D --blocks B --where W [--file F]
    python .claude/scripts/needs.py ask [--file F]
    python .claude/scripts/needs.py list [--status open|reported|hold|done|active] [--kind K] [--file F]
    python .claude/scripts/needs.py set-status NE-3 "reported" [--file F]
    python .claude/scripts/needs.py check [--file F]

`question` is the exact words to put to the user, a plain question they can
answer. It is required when a record needs their attention, and `ask` prints
every open question in full, oldest first: a label or a title is not a
question, and listing one is not asking it.

Exit codes: 0 ok; 2 error (nothing written).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _needs_file_name() -> str:
    try:
        marker = json.loads((PROJECT_ROOT / ".cleanvibe.json").read_text(encoding="utf-8"))
        return marker.get("needs_file") or "NEEDS-USER.md"
    except (OSError, ValueError):
        return "NEEDS-USER.md"


DEFAULT_FILE = str(PROJECT_ROOT / _needs_file_name())
HEADER = "# Needs you\n"
REQUIRED = ["kind", "do", "blocks", "where", "raised", "status"]
OPTIONAL = ["needs", "question", "default", "notes"]
KINDS = {"action", "decision", "report", "conversation"}
# What it needs from the user: their body (at the computer, somewhere physical)
# or their attention (a decision, a yes, their details). Unsure means attention.
NEEDS = {"body", "attention"}

HEADING_RE = re.compile(r"^## NE-(\d+): (.+?)\s*$")
FIELD_RE = re.compile(r"^- \*\*([a-z]+):\*\* (.*?)\s*$")
DATE = r"\d{4}-\d{2}-\d{2}"
STATUS_RE = re.compile(rf"^(open|reported|hold until {DATE}|done {DATE})$")


class RecordError(ValueError):
    """The file or a requested change does not follow the format."""


@dataclass
class Record:
    number: int
    title: str
    fields: dict[str, str] = field(default_factory=dict)

    @property
    def id(self) -> str:
        return f"NE-{self.number}"

    @property
    def state(self) -> str:
        """The status word alone: open, reported, hold or done."""
        return self.fields["status"].split()[0]

    def render(self) -> str:
        lines = [f"## {self.id}: {self.title}"]
        for name in REQUIRED + OPTIONAL:
            if name in self.fields:
                lines.append(f"- **{name}:** {self.fields[name]}")
        return "\n".join(lines) + "\n"


def validate(rec: Record) -> None:
    missing = [n for n in REQUIRED if not rec.fields.get(n)]
    if missing:
        raise RecordError(f"{rec.id}: missing field(s): {', '.join(missing)}")
    unknown = [n for n in rec.fields if n not in REQUIRED + OPTIONAL]
    if unknown:
        raise RecordError(f"{rec.id}: unknown field(s): {', '.join(unknown)}")
    if rec.fields["kind"] not in KINDS:
        raise RecordError(f"{rec.id}: kind must be action, decision, report or conversation, not {rec.fields['kind']!r}")
    if not re.fullmatch(DATE, rec.fields["raised"]):
        raise RecordError(f"{rec.id}: raised must be YYYY-MM-DD, not {rec.fields['raised']!r}")
    if not STATUS_RE.match(rec.fields["status"]):
        raise RecordError(f"{rec.id}: bad status {rec.fields['status']!r}")
    if rec.fields["kind"] == "decision" and not rec.fields.get("default"):
        raise RecordError(f"{rec.id}: a decision needs a default")
    if "needs" in rec.fields and rec.fields["needs"] not in NEEDS:
        raise RecordError(f"{rec.id}: needs must be body or attention, not {rec.fields['needs']!r}")
    if rec.fields["kind"] == "conversation" and rec.fields.get("needs") != "attention":
        raise RecordError(f"{rec.id}: a conversation needs attention (the user in the chat)")


def parse(text: str) -> list[Record]:
    """Parse needs-file text into records, validating each one."""
    records: list[Record] = []
    current: Record | None = None
    for lineno, line in enumerate(text.splitlines(), 1):
        m = HEADING_RE.match(line)
        if m:
            current = Record(int(m.group(1)), m.group(2))
            records.append(current)
            continue
        if current is None:
            continue
        f = FIELD_RE.match(line)
        if f:
            name, value = f.groups()
            if name in current.fields:
                raise RecordError(f"line {lineno}: {current.id} repeats field {name!r}")
            current.fields[name] = value
        elif line.startswith("## "):
            raise RecordError(f"line {lineno}: heading is not '## NE-<n>: <title>': {line!r}")
    seen: set[int] = set()
    for rec in records:
        if rec.number in seen:
            raise RecordError(f"{rec.id} appears twice")
        seen.add(rec.number)
        validate(rec)
    return records


def render(records: list[Record]) -> str:
    return HEADER + "".join("\n" + r.render() for r in records)


def load(path: Path) -> list[Record]:
    if not path.exists():
        return []
    return parse(path.read_text(encoding="utf-8"))


def save(path: Path, records: list[Record]) -> None:
    """Write atomically, so a reader never sees half a file."""
    text = render(records)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".needs-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def add(path: Path, *, title: str, kind: str, do: str, blocks: str, where: str,
        needs: str | None = None, default: str | None = None, notes: str | None = None,
        question: str | None = None, today: dt.date | None = None) -> Record:
    if kind == "conversation" and not needs:
        needs = "attention"
    if needs == "attention" and not (question or "").strip():
        raise RecordError("a record that needs their attention needs --question: "
                          "the exact words to ask them")
    records = load(path)
    number = max((r.number for r in records), default=0) + 1
    fields = {"kind": kind, "do": do, "blocks": blocks, "where": where,
              "raised": (today or dt.date.today()).isoformat(), "status": "open"}
    if kind == "conversation" and not needs:
        needs = "attention"
    if needs:
        fields["needs"] = needs
    if question:
        fields["question"] = question.strip()
    if default:
        fields["default"] = default
    if notes:
        fields["notes"] = notes
    for name, value in fields.items():
        if "\n" in value:
            raise RecordError(f"{name} must be one line")
    rec = Record(number, title.strip(), fields)
    validate(rec)
    records.append(rec)
    save(path, records)
    return rec


def set_status(path: Path, record_id: str, status: str) -> Record:
    if not STATUS_RE.match(status):
        raise RecordError(f"bad status {status!r}: use open, reported, "
                          "'hold until YYYY-MM-DD' or 'done YYYY-MM-DD'")
    records = load(path)
    for rec in records:
        if rec.id == record_id.upper():
            rec.fields["status"] = status
            save(path, records)
            return rec
    raise RecordError(f"no record {record_id}")


def select(records: list[Record], status: str | None, kind: str | None = None) -> list[Record]:
    """Filter by status word ('active' means everything not done) and kind."""
    if kind is not None:
        records = [r for r in records if r.fields.get("kind") == kind]
    if status is None:
        return records
    if status == "active":
        return [r for r in records if r.state != "done"]
    return [r for r in records if r.state == status]


def question_of(rec: Record) -> str:
    """The words to put to the user: the record's question, else its do."""
    return rec.fields.get("question") or rec.fields["do"]


def open_questions(records: list[Record], today: dt.date | None = None) -> list[Record]:
    """Records still to ask, oldest first: open, reported, or held until a
    date that has passed (a hold ends on its date; it is not a resting place)."""
    today_s = (today or dt.date.today()).isoformat()

    def waiting(r: Record) -> bool:
        if r.state in ("open", "reported"):
            return True
        return r.state == "hold" and r.fields["status"].split()[-1] <= today_s

    return sorted((r for r in records if waiting(r)), key=lambda r: (r.fields["raised"], r.number))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--file", default=DEFAULT_FILE, help="path to the needs file")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add")
    a.add_argument("--title", required=True)
    a.add_argument("--kind", required=True, choices=sorted(KINDS))
    a.add_argument("--do", required=True)
    a.add_argument("--blocks", required=True)
    a.add_argument("--where", required=True)
    a.add_argument("--needs", choices=sorted(NEEDS),
                   help="body: they must be at the computer or somewhere physical; "
                        "attention: a decision or answer from anywhere (unsure: attention). "
                        "Required, except for a conversation, which is always attention")
    a.add_argument("--question",
                   help="the exact words to ask the user; required when it needs their attention")
    a.add_argument("--default")
    a.add_argument("--notes")

    sub.add_parser("ask", help="print every open question in full, oldest first")

    ls = sub.add_parser("list")
    ls.add_argument("--status", choices=["open", "reported", "hold", "done", "active"])
    ls.add_argument("--kind", choices=sorted(KINDS))

    s = sub.add_parser("set-status")
    s.add_argument("id")
    s.add_argument("status")

    sub.add_parser("check")

    args = ap.parse_args(argv)
    path = Path(args.file)
    try:
        if args.cmd == "add":
            if args.needs is None and args.kind != "conversation":
                raise RecordError("--needs is required (body or attention)")
            rec = add(path, title=args.title, kind=args.kind, do=args.do,
                      blocks=args.blocks, where=args.where, needs=args.needs,
                      default=args.default, notes=args.notes, question=args.question)
            print(f"added {rec.id}: {rec.title}")
        elif args.cmd == "ask":
            waiting = open_questions(load(path))
            if not waiting:
                print("nothing waits on the user")
            for rec in waiting:
                print(f"{question_of(rec)} ({rec.id}, raised {rec.fields['raised']})")
        elif args.cmd == "list":
            for rec in select(load(path), args.status, args.kind):
                print(f"{rec.id} [{rec.fields['status']}] {rec.title} ({rec.fields['where']})")
        elif args.cmd == "set-status":
            rec = set_status(path, args.id, args.status)
            print(f"{rec.id} is now {rec.fields['status']}")
        elif args.cmd == "check":
            print(f"{path}: {len(load(path))} record(s), all valid")
    except RecordError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
