"""Default templates that cleanvibe injects into new projects.

The CLAUDE.md template is the core of cleanvibe. It shapes how Claude Code
behaves inside a repo by enforcing documentation discipline, meaningful commits,
queue-driven planning, and thoughtful work tracking.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from string import Template

from . import __version__, htmltext
from .arxiv import ArxivPaper, _slugify
from .clawrxiv import ClawrxivPaper


# ---------------------------------------------------------------------------
# Shared CLAUDE.md building blocks
#
# As of v1.14.0 the workflow rules, writing rule, cron playbook, weekly-update
# check, and emergency-stop text are no longer inlined into CLAUDE.md — they
# ship as standalone skills (see skills.py), vendored into each repo's
# .claude/skills/ by scaffold.write_skills(). CLAUDE.md now carries only the
# short SKILLS_POINTER below plus project-specific content. The old
# _CLAUDE_CORE_RULES / _WRITING_SECTION / _common_claude_tail helpers were
# removed in v1.14.0; the replication templates were already exempt from the
# cron tail and are unaffected.
# ---------------------------------------------------------------------------

BEHAVIOR_RULES = """## Long command series run in strict order
When the user gives a long series of commands, treat it as a long series of commands to be
executed in relatively STRICT ORDER, one after another, EVEN IF the order seems not to make
sense or seems inefficient. The sequencing is intentional — the user organizes the steps so
states change in the order they want. Do not reorder, merge, or skip steps.

## Not-done taxonomy (never "deliberately deferred")
When work is NOT done, tag it with exactly ONE of: **NEEDS-DECISION** (name the decision +
who decides), **BLOCKED-ON-USER-ACTION** (a real-world action only the user can take — name
it), **BLOCKED-ON-EXTERNAL** (CI / a remote / a third party / another session's unpushed
commit — name it + the unblock signal), **NEEDS-INVESTIGATION** (not understood yet — a
to-do for the next tick, never a resting place), **UNSAFE-TO-GUESS** (could cause damage —
name the risk + what makes it safe), or **OUT-OF-SCOPE** (another repo's job — name it).
LOAD-BEARING DEFAULT: if it fits none of these with a specifically-named blocker, it is NOT
deferred — DO IT NOW. Bare "deliberately not done" / "blocked on <person>" is banned."""


SKILLS_POINTER = """## Skills

Workflow behaviors live as skills in `.claude/skills/` (auto-discovered by Claude Code):
`emergency-stop`, `cron-is-local`, `autonomous-loop`, `queue-driven-workflow`,
`research-practice`, `writing-style`, `cleanvibe-update-check`, `browser-persistence`, `needs-user`, `session-procedures`. They are vendored into this repo and kept
current by the `cleanvibe-update-check` skill.

**Web pages:** when a fetch fails or a task needs a website, follow `browser-persistence`: open
it in Claude in Chrome before giving up, try different approaches before stopping, and hand a
step to the user by leaving its tab open (say which window) instead of closing it.

- **Last cleanvibe update check:** `never`
- **Updates source:** <https://cleanvibe.emmaleonhart.com/updates.md>"""


def claude_md(project_name: str) -> str:
    date = datetime.now().strftime("%Y-%m-%d")
    return f"""# {project_name}

{SKILLS_POINTER}

## Project Description
_TODO: Describe what this project is about._

## Architecture and Conventions
_TODO: Document key decisions, file structure, and patterns as they emerge._

{BEHAVIOR_RULES}

# currentDate
Today's date is {date}.
"""


def readme_md(project_name: str) -> str:
    return f"""# {project_name}

> Scaffolded with [cleanvibe](https://github.com/EmmaLeonhart/cleanvibe).

## About

_TODO: Describe what this project does._

## Getting Started

This project was initialized with `cleanvibe new` and is intended to be developed
with AI-assisted coding via Claude Code.

```
cd {project_name}
claude
```
"""


def todo_md(project_name: str) -> str:
    return f"""# {project_name} — Long-Horizon Backlog

**This file is the long-term horizon of the project, not the current session.** `todo.md` holds multi-session goals, architectural ambitions, future capabilities — things we want to get to *eventually*. Items here are *abstract*: they describe a destination, not a step. Concrete, executable steps live in `queue.md`.

**Flow:**

```
todo.md  (abstract horizons)
   ↓  pick an item, decompose it
queue.md  (concrete executable steps)
   ↓  mirror into task tool, execute
devlog.md  (dated entries — "done" lives here)
   +
git log  (narrative history)
```

When work begins, the typical move is: pull an item from `todo.md`, break it into a small ordered set of concrete steps in `queue.md`, mirror those into the task tool, and execute. When a queue item is finished, **delete it from `queue.md` and append a dated entry to `devlog.md` in the same commit**. When all the queue items decomposed from a `todo.md` entry are done, delete the original `todo.md` item too (or replace it with a more specific follow-up that surfaced during the work).

**Session end condition:** the first session ends when `queue.md` is empty, the items remaining in `todo.md` are still too abstract to break down further, and the repository is online with green CI. At that point, stop and hand back.

See the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`) for how `todo.md`, `queue.md`, and the task tool stay in sync.

---

## Backlog

_(Populated during bootstrap from the user interview and the inferred project picture. Each item should be a sentence or short paragraph describing a goal or capability — not a checklist, not a step.)_
"""


def devlog_md(project_name: str, clone: bool = False) -> str:
    """The devlog — where "done" lives, so `queue.md` can stay delete-only.

    `clone=True` produces the variant injected by `cleanvibe clone` for an
    *existing* repo: the first entry tells the agent to backfill the rest of
    the devlog from `git log` / existing release history.
    """
    date = datetime.now().strftime("%Y-%m-%d")
    if clone:
        first_entry = f"""## {date} — cleanvibe onboarding started

Onboarded with `cleanvibe clone` (cleanvibe v{__version__}). This is an
**existing repository**, so the very first onboarding task is to **backfill
the rest of this devlog from `git log`** (tagged releases, milestone
commits, merged feature branches). After that, every finished queue item
appends a new dated entry here.
"""
    else:
        first_entry = f"""## {date} — Project scaffolded

Scaffolded with `cleanvibe new` (cleanvibe v{__version__}). Future entries
land here as queue items get deleted.
"""
    return f"""# {project_name} — Devlog

**This file is where "done" lives.** `queue.md` is delete-only: when a queue
item is finished, the item is **deleted from `queue.md`** and a dated entry
is **appended here**, in the same commit as the work, then pushed. Never
tick a box in place — a checked box left in `queue.md` is the failure mode
this file exists to prevent.

Also record releases (tag + a one-line note), notable milestones, and
anything else worth a chronological trail. Newest entries at the bottom.

This is the **same convention as the cleanvibe repo's own `devlog.md`** —
every cleanvibe-scaffolded project gets one for the same reason.

See the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`) and `queue.md`'s preamble.

---

{first_entry}"""


def _planning_bullets(existing_planning) -> "tuple[str, str]":
    """Extra step-2 and step-5 bullets when ``convert`` found planning files.

    Without them, triage (step 2) would move a ROADMAP.md into ``data_lake/``
    as stray material and step 5 would write a fresh ``todo.md`` beside it.
    """
    if not existing_planning:
        return "", ""
    names = ", ".join(f"`{n}`" for n in existing_planning)
    triage = (
        f"\n   - **Leave the existing planning files where they are:** {names}. "
        "`cleanvibe convert` found them; they are the project's own backlog, "
        "not stray material, and step 5 adopts them."
    )
    adopt = (
        f"\n   - **Build it from the existing planning files ({names}), not "
        "beside them.** Carry every still-open item into `todo.md` (or into "
        "`queue.md` if it is already a concrete step), keep their wording "
        "where you can, and drop items that are clearly done. Then ask the "
        "user whether to delete the originals or keep them; do not delete "
        "them on your own."
    )
    return triage, adopt


def queue_md(project_name: str, existing_planning=None) -> str:
    triage_note, adopt_note = _planning_bullets(existing_planning)
    return f"""# {project_name} — Work Queue

**This file is a queue of *concrete, executable steps*, not a state snapshot.** It lists what is being worked on right now. Finished work lives in `devlog.md` (a dated entry) and `git log`; longer-horizon, *abstract* work lives in `todo.md` and gets decomposed into items here when it's ready to execute. **When an item is done, delete it from this file AND append a dated entry to `devlog.md` in the same commit, then push.** Do not add checkmarks, "done" markers, or status indicators in place. If an item is still here, it is not done.

**Why this file exists:** when a planning step (formal planning mode or just "think before doing") produces a plan, that plan is written here BEFORE execution starts. That way an interrupted session can pick up from the queue rather than from chat context that may be gone.

The purpose of this file is also to bound scope. If a task is not in this queue, it is not in scope for the current session. New ideas go at the bottom of the queue (or to `todo.md` if they are longer-term / architectural), not silently into whatever is being worked on.

See the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`) for how this file, planning mode, and the task tool stay in sync.

**Three-cron playbook.** Extensive work runs under three local `CronCreate` jobs — **work-loop at :03** (the engine that drains `queue.md` and refills it from `todo.md`), **auto-flush at :15** (commit/push backstop), and **status-report at :42** (heartbeat). On a fresh session they are **started** as the opening step (bootstrap step 1 below); on a mid-session **large-scale re-fill** of this queue the FIRST item worked is instead to **kill** the already-running crons. Either way the **last two items are always pinned at the tail** — ensure the three crons are running, then run an end-of-session summary (see the `## Always last` section below and the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`)). Entering planning mode also disables the crons; their restart lives at the end of the queue.

---

## Active — First-session bootstrap

These items are the default opening sequence for a new cleanvibe project. Work them top to bottom. **Delete each item from this file in the same commit that completes it, and append a dated entry to `devlog.md` recording the step.** Push after every step. When this whole section is gone, the project has finished bootstrap and the queue is ready to be repopulated with real product work (see the final item).

1. **Start the three-cron playbook.** Use the `CronCreate` tool to schedule three local crons (all `durable: false`): **work-loop at `3 * * * *`** (sync → take top actionable `queue.md` item / promote from `todo.md` → hold the hard rails → commit + push → one-line report), **auto-flush at `15 * * * *`** (commit + push pending work, no empty commits), and **status-report at `42 * * * *`** (reporting only, no code changes). Together they turn this bootstrap run into a self-sustaining hourly cadence so a long autonomous session can't silently lose the thread. (See the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`); the `## Always last` section pinned at the tail keeps them running — starting them here, restarting them there if a later planning burst / queue re-fill kills them.)

2. **Triage user-supplied files into `data_lake/`.** Look at everything in the repo that isn't part of the cleanvibe scaffold (i.e. anything the user dropped in: notes, exports, spec PDFs, sample data, mockups, etc.).
   - `data_lake/` already exists — the scaffold created it with a `.gitkeep` (so a user could drop files straight into it before this session). Move all such files into `data_lake/` so the project root stays clean. Only the scaffold (`CLAUDE.md`, `README.md`, `queue.md`, `.gitignore`, `LICENSE`, and any source/config files you have explicitly chosen to keep at the root) should live at the top level. Leave the `.gitkeep` in place.
   - If any of these files are `.zip` archives, extract them into `data_lake/` alongside the originals, then add the `.zip` files to `.gitignore` (we keep the extracted contents in git, not the archives).
   - For any file that looks big enough to need Git LFS (rough rule of thumb: >50 MB, or large binary like video/audio/large datasets), STOP and ask the user before doing anything — do not silently commit it, do not silently `git lfs track` it.
   - Commit. Commit message should describe what got moved/extracted and why.{triage_note}

3. **Read the data lake to infer what this project is.** Skim every file in `data_lake/` (text files, READMEs from extracted zips, design notes, spec docs, sample data shapes). Build up a working hypothesis: what is the user trying to build? What domain? What constraints or instructions are stated explicitly?
   - Update `README.md` to reflect this hypothesis: project description, any explicit instructions you found, anything load-bearing for future sessions.
   - Update `CLAUDE.md`'s "Project Description" and "Architecture and Conventions" sections to capture the same context for future Claude sessions.
   - Do NOT touch `queue.md` in this commit — the real queue gets written later, after talking to the user.
   - Commit. Commit message should briefly explain how the inferred description was derived (e.g. "Inferred project scope from data_lake/spec.md and data_lake/notes/").

4. **Interview the user about what they actually want to build.** Your inferred picture from the data lake is a starting point, not the spec. Ask the user direct, specific questions to fill in the gaps: what is the goal of the first usable version? What's the longer-term vision (capabilities, integrations, audience) beyond v1? What's in scope vs. out of scope for this session? Are there constraints (language, framework, deployment target, must-integrate-with-X)? What does "done" look like for them today?
   - As answers come in, fold them into `README.md` and `CLAUDE.md` so future sessions inherit the context.
   - Capture both **near-term** answers (what to build now) AND **long-horizon** answers (what's wanted eventually). The long-horizon material is what feeds `todo.md` in the next step.
   - Commit once the picture is concrete enough to plan against.

5. **Create `todo.md` — the long-horizon backlog.** This is the step before any concrete queue gets written. Based on the interview and inferred picture, write `todo.md` as the project's long-term horizon: every multi-session goal, architectural ambition, capability, integration, or future direction the user described. Items here are *abstract destinations*, not steps — they will be decomposed into concrete tasks in `queue.md` later, one at a time, as the work unfolds. `todo.md` is the *basis for* `queue.md`: work flows `todo.md` → `queue.md` → executed → deleted from both.{adopt_note}
   - Use the convention described in the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`) for the file format.
   - Do NOT touch `queue.md` in this commit — populating the real queue is the *next* step.
   - Commit `todo.md` on its own so the long-horizon picture is a reviewable artifact, not buried inside a larger change.

6. **Replace this bootstrap queue with the real project queue.** Pull the first item (or first few items) from `todo.md` and decompose them into a concrete, ordered list of implementation tasks. Write those into the `## Active` section of this file (deleting this bootstrap section entirely as part of the same edit). Each task should be small enough to finish and commit on its own. Mirror the queue into the task tool. As you drain queue items, refill by pulling and decomposing more from `todo.md`.
   - **Keep the `## Always last — restart the three crons and summarize` section pinned at the very bottom of the queue.** It is never deleted; real work items go above it. The real queue's FIRST work item should **start the three crons (work-loop, auto-flush, status-report)** — unless this is a mid-session large-scale re-fill while they are already running, in which case the first item is instead to **kill them** (the pinned tail restarts them). Planning mode disables the crons; the tail brings them back.
   - Commit the new queue.

7. **Create a private GitHub repo and push.** Use whatever GitHub tooling is available (e.g. `gh repo create --private --source=. --push`) to create a private remote and push the current branch. Confirm CI (`.github/workflows/`) is wired up so pushes run tests.

8. **Work the queue until the stop condition.** Pull the top item, do it, **delete it from `queue.md` AND append a dated entry to `devlog.md`** in the same commit as the work, push, let CI run. When `queue.md` empties, refill from `todo.md` by decomposing the next item. New ideas that surface mid-work go to the bottom of the queue (or to `todo.md` if they're longer-horizon), not into the currently-in-flight task. **Stop** when: `queue.md` is empty, the items still in `todo.md` are too abstract to break down further without more user input, and the repository is online with green CI. At that point, hand back to the user.

---

## Always last — restart the three crons and summarize

**These two items stay pinned to the tail of the queue at all times** — below every bootstrap step and below every real work item. They are the closing half of the three-cron lifecycle described in the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`): the crons are **started** at the beginning of extensive work (a fresh session starts them as the opening item; a mid-session large-scale re-fill instead kills the already-running crons as its first item, and planning mode disables them), and these are always the LAST two, after everything else — they bring them back and sign off:

A. **Ensure the three crons are running** — start them if this session never did, restart them if a planning burst / queue re-fill killed them: work-loop (`3 * * * *`), auto-flush (`15 * * * *`), status-report (`42 * * * *`).
B. **Run the status-report action once more, independently** — an end-of-session summary of everything that happened this session.

(During first-session bootstrap these simply sit here at the bottom; they become load-bearing the moment the queue is filled with a large batch of created tasks.)

---

## Pointers

- Long-horizon backlog (abstract goals, source of future queue items): `todo.md`.
- Completed work (chronological, with releases): `devlog.md`.
- Narrative history: `git log`.
"""


def clone_claude_md(project_name: str) -> str:
    date = datetime.now().strftime("%Y-%m-%d")
    return f"""# {project_name} — cleanvibe onboarding

> This repository was **cloned and is being onboarded** by `cleanvibe clone`
> on {date}. cleanvibe checked out a dedicated `cleanvibe-onboarding` branch
> and committed this file plus `queue.md` onto it — the default branch is
> untouched. This is an *existing codebase*, not a fresh project: there is no
> `data_lake/` because nothing was dropped in to triage.

## How to work here

- **Work `queue.md` top to bottom.** It is a small onboarding sequence:
  understand the repo, get its documentation accurate, make `CLAUDE.md` reflect
  the repo's real practices, ensure tests/CI exist, then hand off to the
  repo's own backlog.
- **This file is provisional.** Do not impose cleanvibe conventions on a repo
  that already has its own. As you learn how this project actually works
  (language, framework, test runner, build, commit/branch conventions, CI,
  review norms), **rewrite this `CLAUDE.md`** to capture *those* practices so
  future sessions inherit the real contract — not this placeholder.
- **Commit early and often on the `cleanvibe-onboarding` branch.** Keep
  existing tests green. Don't fight the project's established style.
- If the repo already has planning artifacts (`todo.md`, `queue.md`,
  `ROADMAP`, `BACKLOG`), synthesize their intent rather than overwriting them.

## Workflow Rules (until replaced by the repo's real ones)

- Plan into `queue.md` before executing; **delete finished items from
  `queue.md` AND append a dated entry to `devlog.md` in the same commit as
  the work**, then push. Never tick boxes in place.
- `devlog.md` is where "done" lives — it also records releases and
  milestones. cleanvibe injected a starter `devlog.md` whose first
  onboarding task is to **backfill it from `git log`** so the chronological
  trail is accurate before normal onboarding begins.
- Keep documentation truthful as you go — that is the whole point of this
  onboarding pass.

## Writing

- Do not use "honest", "honesty", or "honestly" — and do not swap in "frank", "frankly", "candid", "candidly", or "transparently", which are the same self-congratulatory move in a different coat. When something failed, name the failure: "it didn't work", "I got that wrong", "this failed" — flat, no qualifier. Tagging a report "honest" implies the rest aren't, and couching a failure as honesty asks for credit for the admission, which is worse than the failure itself. Use a precise positive word ("accurate", "plainly", "truly") only when that is genuinely the meaning — never as a halo on a bad outcome.
"""


def clone_queue_md(project_name: str) -> str:
    return f"""# {project_name} — Onboarding Queue

**This file is a queue, not a state snapshot.** It is the short onboarding
sequence `cleanvibe clone` injects for an *existing* codebase. Finished work
lives in `devlog.md` (dated entries) and `git log`. **When an item is done,
delete it from this file AND append a dated entry to `devlog.md` in the
same commit, then push.** No checkmarks.

See `CLAUDE.md` for how to work in this onboarding branch. Note: there is no
`data_lake/` here — this is a real repository, not dropped-in files.

---

## Active — Onboarding

`cleanvibe clone` already did step 0: cloned the repo, created and checked
out the `cleanvibe-onboarding` branch, and committed these onboarding files
(including a starter `devlog.md`). Work the rest top to bottom; delete each
item AND append a `devlog.md` entry in the commit that completes it.

1. **Backfill `devlog.md` from existing history.** cleanvibe wrote a starter
   `devlog.md` whose first entry only says "onboarding started". Before
   anything else, walk `git log` (and any existing release tags / GitHub
   Releases / CHANGELOG) and backfill chronological milestone entries:
   tagged releases (date + one-line note), major feature merges, big
   refactors, incidents worth remembering. From this point on, every
   finished queue item also gets a dated `devlog.md` entry. Commit.

2. **Read the whole repository.** Build an accurate mental map: directory
   layout, entry points, how to build/run it, how to test it, dependencies,
   CI, and the project's apparent conventions. Capture this understanding as
   you go (it feeds the next two steps).

3. **Make the documentation accurate.** If the repo has docs (`README`, `docs/`,
   wiki) that are stale or thin, correct and extend them to match what the
   code actually does. If documentation is missing, write concise docs
   covering setup, usage, and architecture.

4. **Rewrite `CLAUDE.md` to the repo's real practices.** Replace the
   provisional onboarding text with the project's actual development
   contract: language/framework, test runner, build, commit and branch
   conventions, CI, review norms. This is the durable artifact future
   sessions inherit. **Keep the devlog rule** (delete from queue + append
   dated entry to `devlog.md` in the same commit; never tick boxes).

5. **Tests & CI.** If tests are sparse or absent, add a baseline suite for
   the core paths using the project's existing/most-appropriate framework.
   If there is no CI, add a minimal workflow that runs the tests. Keep any
   existing tests passing.

6. **Synthesize planning artifacts and hand off.** If the repo already has a
   `todo.md` / `queue.md` / `ROADMAP` / `BACKLOG`, merge their intent into the
   repo's own `todo.md` (its real backlog). Then stop driving from THIS
   onboarding queue and start working the repo's own `todo.md`.

If `cleanvibe clone` is run again later, it prepends a fresh onboarding block
to the top of `CLAUDE.md` and `queue.md`. Treat the top-most block as the
current marching orders and reconcile it with the content preserved below it.

---

## Pointers

- The repo's own backlog (work this once onboarding is done): `todo.md`.
- Completed work + releases (chronological): `devlog.md`.
- Narrative history: `git log`.
"""


# ---------------------------------------------------------------------------
# Starting prompts (v1.18.0)
#
# Every mode launches Claude with an initial prompt: the first message in the
# session says the project was started with cleanvibe, which mode, what that
# mode is for, and what to do first. The same prompt goes into the generated
# `!runClaude.bat`, so a relaunch re-orients the session the same way.
#
# The prompt is passed as a command-line argument through `cmd /c` (Windows)
# and a .bat file, so it must stay plain single-line text: none of the
# characters in _PROMPT_UNSAFE, which cmd.exe or batch would interpret.
# ---------------------------------------------------------------------------

_PROMPT_UNSAFE = set('"%^&|<>!\n\r')

_MODE_SUMMARIES = {
    "new": "a fresh project. queue.md holds the bootstrap sequence that sets it up with me.",
    "convert": (
        "an existing directory that cleanvibe just turned into a project. "
        "queue.md starts by catching the docs and devlog up to the existing code."
    ),
    "clone": (
        "a cloned repo on the cleanvibe-onboarding branch. queue.md is the "
        "onboarding sequence: document the repo, then hand off to its own backlog."
    ),
    "research": (
        "an original-research project. The bootstrap pins down the research "
        "question with me, then does a literature review before any building."
    ),
    "original": (
        "an original-research project with no fixed question yet. The bootstrap "
        "runs a topic-finding loop with me before the literature review."
    ),
    "replicate": (
        "a replication of one paper. The paper is local-only under "
        "replication_target (never committed). Running any third-party code "
        "needs my explicit consent first."
    ),
    "replicate-manual": (
        "a replication of a paper I supply by hand. If replication_target is "
        "empty, stop and ask me for the paper. Running any third-party code "
        "needs my explicit consent first."
    ),
    "chat": (
        "a git-tracked conversation about one topic: research and discussion, "
        "little coding. Session logs are saved into sessions/ and committed by "
        "a hook. The first queue item is asking me what I am trying to do."
    ),
}


def starting_prompt(mode: str) -> str:
    """The initial prompt a freshly launched Claude session receives for ``mode``."""
    prompt = (
        f"This project was started with cleanvibe ({mode} mode): "
        f"{_MODE_SUMMARIES[mode]} Read CLAUDE.md and queue.md, then work the "
        f"first item in queue.md. If it is unclear what I am trying to do and I "
        f"am here, ask me; if I am not, make a reasonable assumption and write it "
        f"down."
    )
    bad = _PROMPT_UNSAFE.intersection(prompt)
    if bad:
        raise ValueError(f"starting prompt for {mode!r} has cmd-unsafe characters: {sorted(bad)}")
    return prompt


# Modes whose sessions start with Remote Control on (unnamed), so they can be
# picked up from the Claude app or web: a chat is meant to be continued anywhere.
REMOTE_CONTROL_MODES = frozenset({"chat"})


def claude_command(
    prompt: str | None = None, remote_control: bool = False, name: str | None = None
) -> list:
    """argv that launches Claude.

    `--remote-control [name]` takes an OPTIONAL value, so it must come AFTER the
    prompt: `claude --remote-control "<prompt>"` would read the prompt as the
    session name.

    ``name`` (the project folder's name) becomes the session's display name
    (`--name`: prompt box, /resume picker, terminal title) and the Remote Control
    session name. Without it every cleanvibe session got a near-identical AI
    title from the shared starting prompt. A name cmd.exe would mangle is dropped.
    """
    command = ["claude"]
    if prompt:
        command.append(prompt)
    if name and not _PROMPT_UNSAFE.intersection(name):
        command += ["--name", name]
    else:
        name = None
    if remote_control:
        command.append("--remote-control")
        if name:
            command.append(name)
    return command


def runclaude_bat(mode: str) -> str:
    """`!runClaude.bat` that launches Claude with the ``mode``'s starting prompt."""
    flag = " --remote-control" if mode in REMOTE_CONTROL_MODES else ""
    return f'@echo off\ncd /d "%~dp0"\nclaude "{starting_prompt(mode)}"{flag}\n'


GITIGNORE = """# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
*.egg
.eggs/

# Virtual environments
.venv/
venv/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Environment
.env
.env.local
"""


# ---------------------------------------------------------------------------
# Replication project templates (`cleanvibe replicate`)
#
# A replication project is a standalone cleanvibe project dedicated to one
# paper. Structure: the paper itself lives at `replication_target/paper.pdf`
# (gitignored — NOT in data_lake/); `data_lake/` still exists for other
# downloaded material; the authors' code, if any, is cloned as a git
# submodule under `replication_target/`; the deliverables (a GitHub Pages
# site, a transportable PDF report, and a downloadable ZIP replication
# package) are built by GitHub Actions, never committed as directories.
#
# All text templates below are string.Template (stdlib) — no package data,
# no third-party deps. The workflow YAMLs are static constants (they contain
# GitHub `${{ }}` expressions and must NOT pass through Template).
# ---------------------------------------------------------------------------


def _replication_subs(paper: ArxivPaper) -> dict:
    return {
        "title": paper.title,
        "arxiv_id": paper.arxiv_id,
        "id_with_version": paper.id_with_version,
        "slug": paper.slug,
        "authors": ", ".join(paper.authors) if paper.authors else "unknown",
        "published": paper.published,
        "pdf_url": paper.pdf_url,
        "summary": paper.summary,
        # Prefer the exact version when known. The LaTeX/e-print **source** is
        # the primary download: it is far more token-efficient than the rendered
        # HTML (no base64 figure blobs) and is where authors most often ship a
        # reproduction recipe. HTML is kept available as a tertiary fallback.
        "src_url": f"https://arxiv.org/src/{paper.id_with_version}",
        "html_url": f"https://arxiv.org/html/{paper.id_with_version}",
    }


_REPLICATION_CLAUDE_TMPL = Template(
    """# replicating-$slug

## Project Description

This is a **paper replication** project (scaffolded by `cleanvibe replicate`).
The goal is to reproduce the headline results of:

> **$title**
> arXiv:$arxiv_id - $authors - $published
> PDF: $pdf_url - HTML: $html_url

It produces three compounding artifacts (see `docs/replication_framing.md`
in the cleanvibe repo for the full framing): the runnable replication, a
legibility layer (the published findings report), and `SKILL.md` — the
reusable, agent-executable replication methodology.

## Architecture and Conventions

- **The efficient path is recipe-first.** Authors very often ship a
  reproduction recipe right in the paper's e-print source (usually near the
  end). Find and run it FIRST, then verify its output against the paper and
  fill only the gaps. A from-scratch reimplementation is the fallback, not the
  default — it is what burned a huge amount of tokens before this convention.
- **`replication_target/` is the paper's home, and the WHOLE directory is
  gitignored — the paper is copyrighted and is NEVER committed.** It is local
  context only; `python download_paper.py` (re)populates it from arXiv, so if it
  is empty (e.g. a fresh clone) just run that script. Inside it:
  - `replication_target/source/` — the extracted arXiv **LaTeX/e-print
    source**. **Primary** source: the `.tex` reads far more token-efficiently
    than the rendered HTML (no base64 figure blobs) and is where the
    reproduction recipe usually lives.
  - `replication_target/arxiv-source.tar.gz` — the raw source archive.
  - `replication_target/paper.pdf` — the PDF, as a fallback / complete record.
    The paper does NOT go in `data_lake/`.
  - the authors' code, if any, cloned as a **git submodule** in here
    (`git submodule add -f <repo> replication_target/<name>` — the `-f` is
    needed because `replication_target/` is gitignored; the gitlink is a
    *reference* to their repo, not a copy of the paper, so it is fine to commit).
- **`replication_skill.md`** (repo root) — if the source/paper ships a
  reproduction recipe, copy it here and run it first. **`replication/`** — if a
  replication zip is shipped/linked, extract it here (the zip is gitignored,
  its contents committed).
- **`data_lake/`** — other downloaded/supplied material (datasets, notes,
  exports). Same cleanvibe convention as every project. The paper is NOT here.
- **`src/`** — your reimplementation (only the gaps the recipe didn't cover).
  **`scripts/run.py`** — the entry point CI invokes. **`results/`** — metrics
  JSON (gitignored). **`FINDINGS.md`** — the report (reproduced vs. reported,
  what the recipe covered vs. what you filled, gaps, divergences).
- **Go live early.** Create a PRIVATE GitHub repo and push near the start so
  every commit pushes and CI builds as you go — don't leave it local-only.
- **Deliverables are built by GitHub Actions, not committed.**
  `.github/workflows/pages.yml` publishes a **themed** GitHub Pages findings
  site (the shared `report-theme.css` cleanvibe report theme + a color-coded
  replication status badge driven by `paper.json` `status`) + PDF report;
  `.github/workflows/package.yml` builds the downloadable ZIP replication
  package. The repo is **private** by default, so `pages.yml` uploads the
  findings site + PDF as a workflow artifact and skips the Pages deploy (free
  GitHub Pages needs a public repo). Going public is the user's call; once it
  is public (or the repo variable `CLEANVIBE_PAGES=true` is set on a paid
  plan), `pages.yml` auto-enables Pages itself and deploys.
  Vision for the site shape: http://latent-space.emmaleonhart.com/

## Workflow Rules

- **Commit early and often.** Every meaningful change gets a descriptive commit.
- **Plan into `queue.md` first, then execute.** The replication plan already
  lives in `queue.md` (derived from `SKILL.md`). Work it top to bottom.
- **Finishing a queue item = delete from `queue.md` + append dated entry to
  `devlog.md`**, in the same commit as the work, then push. Never tick
  boxes in place. `devlog.md` is also where you record the replication's
  releases/milestones (source acquired, recipe found/run, environment pinned,
  first reproduced number, FINDINGS published, Pages live).
- **Keep `SKILL.md` truthful.** It is the compounding artifact. If you
  deviated from its plan, edit the plan to match what you actually did.
- **Keep this file and `README.md` current** as the replication takes shape.

## Writing

- Do not use "honest", "honesty", or "honestly" — and do not swap in "frank", "frankly", "candid", "candidly", or "transparently", which are the same self-congratulatory move in a different coat. When something failed, name the failure: "it didn't work", "I got that wrong", "this failed" — flat, no qualifier. Tagging a report "honest" implies the rest aren't, and couching a failure as honesty asks for credit for the admission, which is worse than the failure itself. Use a precise positive word ("accurate", "plainly", "truly") only when that is genuinely the meaning — never as a halo on a bad outcome.
"""
)


_REPLICATION_QUEUE_TMPL = Template(
    """# replicating-$slug - Work Queue

**This file is a queue of concrete, executable steps, not a state snapshot.**
Finished work lives in `devlog.md` (dated entries) and `git log`;
longer-horizon items live in `todo.md`. **When an item is done, delete it
from this file AND append a dated entry to `devlog.md` in the same commit,
then push.** No checkmarks, no status indicators in place.

**Why this file exists:** the replication plan is written here BEFORE
execution so an interrupted session resumes from the queue, not from chat.
The canonical methodology is `SKILL.md`; this queue is its executable form.

---

## Active — Replicate "$title" (arXiv:$arxiv_id)

The scaffold already made commit 1 (the framework) AND commit 2 (the extracted
arXiv source). The efficient path is: read the source, **find and run the
authors' reproduction recipe FIRST**, then verify its output against the paper
and fill only the gaps. From-scratch reimplementation is the fallback, not the
default. Work top to bottom; delete each item in the same commit that completes
it (and append to `devlog.md`).

1. **STOP — get explicit user consent before running ANY external/cloned code.**
   This is the first thing you do, before anything else. Replicating this paper
   means executing code you did not write: the authors' reproduction recipe /
   replication scripts, a cloned repo, a downloaded zip. Per harness safety
   requirements, **ask the user for explicit consent to run such code and wait
   for their answer before executing any of it.** Reading the paper, the
   `source/`, and the recipe text is fine — *running* third-party code is the
   gated action. (Downloading the arXiv source and extracting the tarball is
   plain data handling, already done by the scaffolder, and is not gated.)
   Before asking, run `cleanvibe scan .` and put its summary in the question.
   It is a pattern match, not a review, so still only proceed if the user
   trusts the source.

2. **Read the already-extracted source.** The scaffolder downloaded the arXiv
   **e-print source** ($src_url) to `replication_target/source/` **locally** —
   far cheaper to read than the rendered HTML, which embeds figures as huge
   base64 blobs. Read the paper straight from the `.tex` in `source/` — no
   HTML→markdown step. `replication_target/` is **gitignored and NEVER committed**
   (the paper is copyrighted); it is local context only. If `source/` is empty —
   a fresh clone, an offline scaffold, or a PDF-only paper — run
   `python download_paper.py` to repopulate it (a plain download, not
   third-party code, so it is not gated). Do NOT commit the paper.

3. **Create the GitHub repo and push — now, not at the end.** Create a PRIVATE
   repo and push: `gh repo create --private --source=. --push` (private by
   default; publishing the Pages site is a separate decision for the user). From here on every commit pushes, so CI and
   Pages build as you go. (This is the step the v1.4.0 flow missed — the
   replication ran entirely locally and never went live.)

4. **Before any deep analysis: find the reproduction recipe in the source.**
   This is the highest-leverage step and it comes before reading the whole
   paper. Authors very often ship a recipe right in the e-print source —
   usually near the end of the paper: a `SKILL.md` / `AGENTS.md`, a
   `reproduce.*` / `replicate.*` / `run.sh` script, a `Makefile` reproduce
   target, a Dockerfile, or a **replication zip** referenced in the text.
   `download_paper.py` prints candidate files; also grep the `.tex` in `source/`
   for "reproduc", "replicat", "skill", "github.com", and asset/zip URLs.
   - Found a **skill/recipe file** → copy it to the repo root as
     `replication_skill.md` and commit.
   - Found a **replication zip** (in the source or linked in the paper) →
     download/extract it into `replication/` (add the zip to `.gitignore`,
     commit the extracted contents).
   - Found the **authors' code repo** → add it as a git submodule under
     `replication_target/` and record the decision in `notes/sources.md`.
   - Found nothing → note that in `notes/sources.md`; the rest of the queue is
     your from-scratch path.

5. **If a recipe exists, RUN IT FIRST and let it drive the rest.** (Only after
   the user's consent from step 1.) Set up just enough environment to execute
   it, run it, and capture its output into
   `results/`. Then read the paper and assess **how much of the headline claims
   the recipe's output actually reproduces** — which numbers/figures it covers
   and which it doesn't. Record this in `notes/sources.md`. With a working
   recipe, most of what follows is *verifying its output against the paper*, not
   reimplementing from scratch. Commit.

6. **Check ALL references — always, recipe or not.** Walk the bibliography and
   confirm the key cited results / datasets / baselines the paper leans on
   actually say what the paper claims. This runs in every replication. Record
   anything load-bearing or surprising in `notes/claims.md`. Commit.

7. **Record `notes/claims.md`** — scoped to whatever the recipe did NOT already
   cover: headline claim(s); datasets (version/hash, where they live);
   models/methods in re-implementable detail; evaluation metrics and the exact
   reported numbers; compute envelope (GPU type, hours, memory — decides if CI
   can auto-run it). If the recipe covered everything, this is a short
   confirmation. Commit.

8. **Reimplement only the uncovered claims** under `src/` (skip anything the
   recipe already reproduced; scope to the headline claim, not every ablation).
   Pin the environment in `requirements.txt` / `environment.yml` to versions
   that work. Commit as you go.

9. **Run the full replication** via `scripts/run.py` (the CI entry point);
   capture metrics as JSON into `results/`. Commit.

10. **Write `FINDINGS.md`:** reproduced vs. reported numbers (table); what the
    recipe covered vs. what you filled; gaps (hyperparameters, preprocessing,
    omitted architecture details) and where/why it diverged. Commit and push.

11. **Publish and finish.** Set the replication verdict in `paper.json`
    `status` — `replicated` / `failed` / `insufficient-hardware` — so the
    report's big status badge turns green / red / amber (it defaults to
    `in-progress`, blue). Confirm `.github/workflows/pages.yml` (themed site +
    PDF report) and `.github/workflows/package.yml` (ZIP) run green; set
    Settings → Pages → Source: GitHub Actions. Keep `SKILL.md` (and
    `replication_skill.md`, if you found one) truthful to what you actually did.
    **Stop / hand back** when `FINDINGS.md` reports at least one headline number
    with its reproduced value, `scripts/run.py` runs end-to-end from a clean
    clone (or documents the un-automatable data step), the repo is pushed
    (private by default), and the pages workflow is green.

---

## Pointers

- Methodology / definition of done: `SKILL.md`.
- Long-horizon items: `todo.md`.
- Completed work + replication milestones (chronological): `devlog.md`.
- Narrative history: `git log`.
"""
)


_REPLICATION_SKILL_TMPL = Template(
    """---
name: replicate-$slug
description: Replicate the methods of "$title" (arXiv:$arxiv_id) and produce a runnable artifact, a published findings report, and a downloadable replication package.
---

# Replicate: $title

arXiv:$arxiv_id - $authors - $published
PDF: $pdf_url - HTML: $html_url

## Prerequisite

If `replication_target/source/` is empty, run `python download_paper.py`
first. It fetches the arXiv **LaTeX/e-print source** ($src_url), extracts it to
`replication_target/source/`, and saves the PDF as a fallback. Read the `.tex`
in `source/` directly — it is far more token-efficient than the rendered HTML
(no base64 figure blobs) and is where the authors' reproduction recipe usually
lives. Fall back to the PDF only for PDF-only submissions.

## Plan

The efficient path: get the source, **find the authors' reproduction recipe
FIRST**, run it, then verify its output against the paper and fill only the
gaps. Reimplementing from scratch is the fallback, not the default.

> **Consent gate (do this before running anything):** replication runs code you
> did not write (the recipe / cloned scripts / a downloaded zip). Per harness
> safety requirements, ask the user for explicit consent before executing ANY
> such code, and wait for their answer. Reading the paper/source/recipe is fine;
> *running* third-party code is gated. Run `cleanvibe scan .` first and include
> its summary when you ask.

1. **Acquire the LaTeX source.** The scaffolder already downloaded + extracted
   the e-print source to `replication_target/source/` **locally** and saved the
   PDF — read the `.tex` directly. The whole `replication_target/` is gitignored
   and **NEVER committed** (the paper is copyrighted). If `source/` is empty
   (fresh clone / offline scaffold), run `python download_paper.py` to
   repopulate it; that is a plain download, not gated. Never commit the paper.

2. **Go live early.** Create a PRIVATE GitHub repo and push
   (`gh repo create --private --source=. --push`) so every later commit pushes
   and Pages/CI build as you go — don't leave it local-only.

3. **Find the reproduction recipe in the source — before reading the whole
   paper.** Authors often ship one near the end of the paper: a `SKILL.md` /
   `AGENTS.md`, a `reproduce.*` / `replicate.*` / `run.sh` script, a `Makefile`
   target, a Dockerfile, or a **replication zip**. `download_paper.py` flags
   candidates; also grep the `.tex` for "reproduc"/"replicat"/"skill"/
   "github.com". Copy a recipe file to `replication_skill.md`; extract a
   replication zip into `replication/`; add the authors' code repo as a **git
   submodule** under `replication_target/`. Record findings in
   `notes/sources.md`.

4. **Run the recipe first** (if any): set up just enough to execute it, capture
   output to `results/`, and assess how much of the paper's headline claims it
   reproduces. With a working recipe the rest is verification, not from-scratch
   reimplementation.

5. **Check ALL references** — every run, recipe or not. Confirm the key cited
   results/datasets/baselines the paper relies on say what it claims.

6. **Record `notes/claims.md`** — scoped to what the recipe didn't cover:
   headline claim(s); datasets (version/hash, location); models/methods in
   re-implementable detail; metrics and exact reported numbers; compute envelope
   (decides if CI can auto-run this).

7. **Reimplement only the gaps** under `src/`; pin `requirements.txt` /
   `environment.yml`. Scope to the headline claim, not every ablation.

8. **Run the replication.** `scripts/run.py` so CI can invoke it; metrics →
   `results/`.

9. **Write the findings.** `FINDINGS.md`: reproduced vs. reported (table);
   what the recipe covered vs. what you filled; gaps and divergences.

10. **Publish.** GitHub Pages deploys the findings + a transportable PDF report
    (`.github/workflows/pages.yml`); a ZIP replication package is built
    (`.github/workflows/package.yml`). The repo is private by default, so the
    report is a workflow artifact until the user makes the repo public.

## Budget guardrails

- If the paper's reported compute is more than ~4 GPU-hours on a single
  consumer GPU, mark this replication **not CI-runnable** in `paper.json` and
  document the reduced-scale variant instead.
- Prefer deterministic seeds and logged hashes so reruns are comparable.

## Definition of done

- `FINDINGS.md` exists and reports at least one headline number from the
  paper, with the reproduced value next to it.
- `scripts/run.py` runs end-to-end from a clean clone (or documents the data
  step that can't be automated).
- The repo is pushed (private by default); the pages workflow and the ZIP
  package build green in Actions.
- This file still reflects how you actually did it — if you deviated, edit
  the plan above.
"""
)


_REPLICATION_README_TMPL = Template(
    """# Replicating: $title

**arXiv:** [$arxiv_id]($pdf_url) - **HTML:** [$arxiv_id]($html_url)
**Authors:** $authors
**Published:** $published

## Abstract

$summary

## Replication status

Not started. The agent-executable plan is in [`SKILL.md`](./SKILL.md);
the concrete step queue is in [`queue.md`](./queue.md). The efficient path is
**recipe-first**: get the LaTeX source, find and run the authors' reproduction
recipe (often shipped right in the paper), then verify it against the paper and
fill only the gaps.

## What this repo produces

Three compounding artifacts:

1. **The replication** — runnable code under `src/` + `scripts/run.py`.
2. **The legibility layer** — `FINDINGS.md`, published as a GitHub Pages
   site with a transportable PDF report (built by GitHub Actions).
3. **`SKILL.md`** — a reusable, agent-executable replication methodology.

## Layout

- `replication_target/` — the paper's home; the **whole directory is gitignored
  and NEVER committed** (the paper is copyrighted — local context only). Run
  `python download_paper.py` to (re)populate it if it is empty.
  - `source/` — extracted arXiv LaTeX/e-print source (the primary,
    token-efficient text — read the `.tex` directly).
  - `paper.pdf` — downloaded PDF (fallback / complete record).
  - the authors' code, if any, as a git **submodule** (a reference, not a copy
    of the paper — fine to commit).
- `replication_skill.md` — the authors' recipe, if one is shipped (run first).
- `data_lake/` — other downloaded/supplied material (NOT the paper).
- `src/` — your reimplementation. `scripts/run.py` — CI entry point.
- `results/` — metrics JSON (gitignored). `FINDINGS.md` — the report.
- `paper.json` — frozen metadata pulled from the arXiv API.
- `.github/workflows/` — `pages.yml` (site + PDF), `package.yml` (ZIP).

## Deliverables (GitHub Actions)

This repo is **private** by default, so `pages.yml` uploads the findings site +
PDF report as a workflow artifact. To publish them on GitHub Pages, **make the
repo public** (or set the repo variable `CLEANVIBE_PAGES=true` on a paid
plan); `pages.yml` then deploys them. `pages.yml` builds the report and
`package.yml` builds a downloadable ZIP replication package. Site shape
inspiration: http://latent-space.emmaleonhart.com/
"""
)


_REPLICATION_DOWNLOAD_TMPL = Template(
    '''"""Fetch arXiv:$id_with_version into replication_target/.

The **primary** download is the arXiv LaTeX / e-print **source**
(arxiv.org/src/...). It is far more token-efficient to read than the rendered
HTML (which embeds figures as huge base64 data-URIs you would otherwise have to
strip) and the .tex files read cleanly. It is also where authors most often
ship a reproduction recipe -- a SKILL.md / AGENTS.md, a reproduce/replicate/
run.sh script, a Makefile target, a Dockerfile, or a link to a replication zip
-- usually near the end of the paper.

This script downloads the source archive, extracts it to
``replication_target/source/``, saves the PDF as a fallback / complete record,
and prints any files that look like a reproduction recipe so the agent can find
and run it FIRST. Everything it writes lands under ``replication_target/``,
which is **gitignored** — the paper is copyrighted and is NEVER committed; this
fetch is local context only. If the directory is empty, just run this script
again to repopulate it.

arXiv submissions come in a few shapes; all are handled:
  * a gzip-compressed tar (the common case: many files)  -> extracted
  * a single gzip-compressed .tex (single-file paper)    -> source/main.tex
  * a PDF-only submission (no source available)          -> paper.pdf

arXiv rate-limits (HTTP 429/503), so requests retry with backoff that honours
the Retry-After header. Stdlib only.
"""

from __future__ import annotations

import gzip
import io
import socket
import sys
import tarfile
import time
import urllib.error
import urllib.request
from pathlib import Path

SRC_URL = "$src_url"
PDF_URL = "$pdf_url"
HTML_URL = "$html_url"
ARXIV_ID = "$arxiv_id"

_TARGET = Path(__file__).parent / "replication_target"
_SOURCE = _TARGET / "source"
_MAX_RETRIES = 4
_BASE_BACKOFF = 3.0  # arXiv asks for ~3s between requests
# Socket read timeouts come up as plain TimeoutError (3.10+) or socket.timeout
# (3.9) and are NOT a subclass of urllib.error.URLError, so they need their
# own except-clause to participate in the retry loop.
_TIMEOUT_ERRORS = (TimeoutError, socket.timeout)

# Filenames that suggest a ready-made reproduction recipe / replication asset.
_RECIPE_HINTS = (
    "skill", "agents", "reproduc", "replicat", "run.sh", "makefile",
    "dockerfile", ".zip",
)


def _retry_after(err):
    val = err.headers.get("Retry-After") if err.headers else None
    try:
        return max(0.0, float(val)) if val else None
    except ValueError:
        return None


def _get(url):
    """GET url with retry/backoff for arXiv rate limiting; return bytes."""
    backoff = _BASE_BACKOFF
    for attempt in range(_MAX_RETRIES):
        last = attempt == _MAX_RETRIES - 1
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "cleanvibe-replicate"}
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and not last:
                wait = _retry_after(e) or backoff
                print(f"  rate-limited (HTTP {e.code}); retrying in {wait:.0f}s")
                time.sleep(wait)
                backoff *= 2
                continue
            raise
        except (urllib.error.URLError, *_TIMEOUT_ERRORS) as e:
            if last:
                raise
            print(f"  transient error ({e!r}); retrying in {backoff:.0f}s")
            time.sleep(backoff)
            backoff *= 2
    raise AssertionError("unreachable")


def _safe_extract(tar, dest):
    """Extract ``tar`` into ``dest``, refusing any member that escapes it."""
    dest = dest.resolve()
    members = tar.getmembers()
    for m in members:
        target = (dest / m.name).resolve()
        if dest != target and dest not in target.parents:
            raise RuntimeError(f"unsafe path in archive: {m.name!r}")
    try:
        # Python 3.12+ : the hardened 'data' filter (also silences the 3.14
        # deprecation warning). Older Pythons don't accept the kwarg.
        tar.extractall(dest, filter="data")
    except TypeError:
        tar.extractall(dest)
    return members


def _extract_source(data):
    """Turn raw /src bytes into files under source/. Returns list of rel paths.

    Handles the three arXiv source shapes (gzip-tar, single gzip-tex, PDF-only).
    """
    # PDF-only submission: no source to extract; let the PDF fetch cover it.
    if data[:5] == b"%PDF-":
        print("  source is a PDF-only submission; no .tex source available")
        return []

    _SOURCE.mkdir(parents=True, exist_ok=True)

    # Most submissions: a (gz/bz2/xz) tar of the project.
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as tar:
            members = _safe_extract(tar, _SOURCE)
        names = [m.name for m in members if m.isfile()]
        print(f"  extracted {len(names)} file(s) to {_SOURCE}")
        return names
    except tarfile.ReadError:
        pass

    # Single-file submission: gzip of one .tex (no tar wrapper).
    try:
        tex = gzip.decompress(data)
        out = _SOURCE / "main.tex"
        out.write_bytes(tex)
        print(f"  single-file source -> {out}")
        return ["main.tex"]
    except (OSError, EOFError):
        pass

    # Unknown container: save the raw archive so nothing is lost.
    raw = _TARGET / "arxiv-source.bin"
    raw.write_bytes(data)
    print(f"  could not recognise source container; saved raw -> {raw}")
    return []


def _flag_recipes(names):
    """Print source files whose names hint at a reproduction recipe."""
    hits = [n for n in names if any(h in n.lower() for h in _RECIPE_HINTS)]
    if hits:
        print("\\n  *** candidate reproduction recipe(s) in the source — "
              "look at these FIRST: ***")
        for n in hits:
            print(f"      {n}")
    else:
        print("\\n  no obvious recipe filenames in the source; grep the .tex "
              "for 'reproduc'/'replicat'/'github.com' and check the paper's end")


def _save_binary(url, out, *, optional=False):
    if out.exists() and out.stat().st_size > 0:
        print(f"already present: {out}")
        return True
    print(f"downloading {url} -> {out}")
    try:
        data = _get(url)
    except urllib.error.HTTPError as e:
        if optional:
            print(f"  skipped (HTTP {e.code})")
            return False
        raise
    out.write_bytes(data)
    print(f"  wrote {out.stat().st_size} bytes")
    return data


def main() -> int:
    _TARGET.mkdir(parents=True, exist_ok=True)

    # 1) The LaTeX/e-print source — primary, token-efficient, recipe-bearing.
    if _SOURCE.exists() and any(_SOURCE.iterdir()):
        print(f"source already extracted: {_SOURCE}")
    else:
        print(f"downloading source {SRC_URL}")
        try:
            data = _get(SRC_URL)
            # Keep the raw archive too (gitignored) for provenance.
            (_TARGET / "arxiv-source.tar.gz").write_bytes(data)
            names = _extract_source(data)
            _flag_recipes(names)
        except urllib.error.HTTPError as e:
            print(f"  source unavailable (HTTP {e.code}); relying on the PDF")

    # 2) The PDF — fallback / complete visual record.
    _save_binary(PDF_URL, _TARGET / "paper.pdf")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''
)


REPLICATION_GITIGNORE = """# The paper — downloaded LOCALLY for context, NEVER committed.
# `replication_target/` holds the copyrighted paper (PDF/HTML, extracted LaTeX
# source, clawRxiv markdown). Committing any of it would redistribute the paper,
# so EVERYTHING under the directory is gitignored — only `.gitkeep` is kept so
# the empty directory survives a clone. It is repopulated on demand by
# `python download_paper.py` (re-fetches from the recorded source); if it is
# empty, run that script.
#
# NOTE: this ignores the directory *contents* (`/*`), not the directory itself —
# git can't re-include `.gitkeep` if its parent dir is ignored outright. The
# authors' code, if cloned as a submodule in here, needs `git submodule add -f`
# (the gitlink/.gitmodules are committed; the paper never is).
replication_target/*
!replication_target/.gitkeep
# A downloaded replication zip is ignored; its extracted replication/ contents
# are committed.
replication/*.zip

# Replication outputs
results/
checkpoints/
*.ckpt
*.pt
*.pth
wandb/

# Build / deliverables (produced by GitHub Actions, not committed)
site/
*.zip
report.pdf

# Python
__pycache__/
*.py[cod]
*.egg-info/
.eggs/
dist/
build/

# Virtual environments
.venv/
venv/
env/

# IDE / OS / env
.vscode/
.idea/
*.swp
.DS_Store
Thumbs.db
.env
.env.local
"""


# GitHub Actions: build the findings Pages site + transportable PDF report.
# Static constant — contains ${{ }} expressions; never run through Template.
REPLICATION_PAGES_YML = """# Publishes FINDINGS.md as a GitHub Pages site + a transportable PDF report.
#
# Private repos (the cleanvibe default): GitHub's free plan cannot publish Pages
# from a private repo, so there the Pages steps are skipped and the report is
# uploaded as a plain workflow artifact ("report") instead. Pages runs when the
# repo is public, or when the repo variable CLEANVIBE_PAGES is set to "true"
# (a paid plan that allows Pages on private repos). In that case
# `actions/configure-pages` auto-enables Pages (enablement: true), so there is
# NO manual "Settings -> Pages" toggle to do.

name: pages

on:
  push:
    branches: [main, master]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  build:
    # A private repo builds only when Pages is turned on for it or the run is
    # started by hand, so pushes don't spend Actions minutes.
    if: ${{ !github.event.repository.private || vars.CLEANVIBE_PAGES == 'true' || github.event_name == 'workflow_dispatch' }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Configure Pages (auto-enables Pages if not already on)
        if: ${{ !github.event.repository.private || vars.CLEANVIBE_PAGES == 'true' }}
        uses: actions/configure-pages@v5
        with:
          enablement: true
      - name: Install pandoc
        run: sudo apt-get update && sudo apt-get install -y pandoc
      - name: Build themed findings site + PDF report
        run: |
          mkdir -p site
          # Findings source (falls back to README if FINDINGS.md not written yet)
          SRC=FINDINGS.md
          [ -f "$SRC" ] || SRC=README.md

          # Replication verdict, from paper.json `status` (default in-progress).
          STATUS=in-progress
          if [ -f paper.json ]; then
            STATUS=$(jq -r '.status // "in-progress"' paper.json 2>/dev/null || echo in-progress)
          fi
          case "$STATUS" in
            replicated)            LABEL="Replicated"; CLASS="replicated";;
            failed)                LABEL="Failed to replicate"; CLASS="failed";;
            insufficient-hardware) LABEL="Insufficient hardware to replicate"; CLASS="insufficient";;
            *)                     LABEL="In progress"; CLASS="in-progress";;
          esac

          # Render the findings body (fragment), then wrap it in the shared
          # cleanvibe report theme + the color-coded status badge.
          pandoc "$SRC" -o body.html
          {
            echo '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">'
            echo '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
            echo '<title>Replication report</title><style>'
            [ -f report-theme.css ] && cat report-theme.css
            echo '</style></head><body>'
            echo "<div class=\\"status-badge $CLASS\\">$LABEL</div>"
            cat body.html
            echo '</body></html>'
          } > site/index.html

          pandoc "$SRC" -o site/report.pdf || echo "PDF render skipped"
      - name: Upload report as a workflow artifact (always; the only output on a private repo)
        uses: actions/upload-artifact@v4
        with:
          name: report
          path: site
      - if: ${{ !github.event.repository.private || vars.CLEANVIBE_PAGES == 'true' }}
        uses: actions/upload-pages-artifact@v3
        with:
          path: site

  deploy:
    needs: build
    if: ${{ !github.event.repository.private || vars.CLEANVIBE_PAGES == 'true' }}
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
"""


# GitHub Actions: assemble the downloadable ZIP replication package.
# Static constant — contains ${{ }} expressions; never run through Template.
REPLICATION_PACKAGE_YML = """# Builds a downloadable ZIP "replication package": the replication code plus
# the necessary code from the paper's repo (the submodule), excluding the
# gitignored paper binary and git internals. Uploaded as a build artifact and,
# on a published release, attached as a release asset.

name: package

on:
  workflow_dispatch:
  release:
    types: [published]

permissions:
  contents: write

jobs:
  package:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Build replication package zip
        run: |
          NAME="replication-package"
          git ls-files --recurse-submodules > /tmp/files.txt
          # Drop the (gitignored anyway) paper binaries if present
          grep -v -E 'replication_target/.*\\.(pdf|html)$' /tmp/files.txt > /tmp/keep.txt
          zip -q "$NAME.zip" -@ < /tmp/keep.txt
          echo "built $NAME.zip ($(du -h "$NAME.zip" | cut -f1))"
      - uses: actions/upload-artifact@v4
        with:
          name: replication-package
          path: replication-package.zip
      - name: Attach to release
        if: github.event_name == 'release'
        uses: softprops/action-gh-release@v2
        with:
          files: replication-package.zip
"""


def replication_claude_md(paper: ArxivPaper) -> str:
    return _REPLICATION_CLAUDE_TMPL.substitute(_replication_subs(paper))


def replication_queue_md(paper: ArxivPaper) -> str:
    return _REPLICATION_QUEUE_TMPL.substitute(_replication_subs(paper))


def replication_skill_md(paper: ArxivPaper) -> str:
    return _REPLICATION_SKILL_TMPL.substitute(_replication_subs(paper))


def replication_readme_md(paper: ArxivPaper) -> str:
    return _REPLICATION_README_TMPL.substitute(_replication_subs(paper))


def replication_download_paper_py(paper: ArxivPaper) -> str:
    return _REPLICATION_DOWNLOAD_TMPL.substitute(_replication_subs(paper))


# ---------------------------------------------------------------------------
# Manual / drop-in replication templates (`cleanvibe replicate <folder>`)
#
# When the argument to `cleanvibe replicate` is NOT an arXiv/alphaxiv
# reference, it is treated as a folder name and we scaffold a replication
# project with NO arXiv fetch: no `download_paper.py`, no `paper.json`, no
# network. The user drops the paper PDF(s) into `replication_target/` and any
# supporting material into `data_lake/` by hand. The scaffold's opening
# instructions say this up front. Same downstream structure as the arXiv
# flow (SKILL.md / FINDINGS.md / GitHub Actions deliverables), so the gitignore
# and workflow constants above are reused as-is.
# ---------------------------------------------------------------------------


_URL_DOWNLOAD_TMPL = Template(
    '''"""Re-download the source for this URL-based replication (local only).

The paper was downloaded from a plain web URL at scaffold time into
``replication_target/source/`` (provenance recorded in ``source.json``). That
directory is **gitignored** — the paper is copyrighted and is NEVER committed;
the download is local context only. If the directory is empty (e.g. a fresh
clone), run this script to repopulate it from the recorded URL. An HTML page
is also converted to ``paper.md`` (clean text: no scripts, navigation or
inline images), which is the copy to read.

Stdlib only (``urllib``, ``html.parser``).
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

_HERE = Path(__file__).parent
_SOURCE = _HERE / "replication_target" / "source"


def main() -> int:
    meta = json.loads((_HERE / "source.json").read_text(encoding="utf-8"))
    url = meta.get("source_url")
    if not url:
        print("no source_url in source.json; nothing to download")
        return 1
    _SOURCE.mkdir(parents=True, exist_ok=True)
    print(f"downloading {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "cleanvibe-replicate"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    is_pdf = url.lower().split("?")[0].endswith(".pdf") or data[:5] == b"%PDF-"
    out = _SOURCE / ("paper.pdf" if is_pdf else "paper.html")
    out.write_bytes(data)
    print(f"  wrote {out} ({len(data)} bytes)")
    if not is_pdf:
        md = _SOURCE / "paper.md"
        md.write_text(html_to_markdown(data.decode("utf-8", errors="replace")), encoding="utf-8")
        print(f"  wrote {md} (clean text; read this one)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''
)


_MAIN_MARKER = "\n\ndef main() -> int:"


def url_download_paper_py(source_url: str) -> str:
    # source_url is recorded in source.json and read at runtime; the template
    # itself needs no substitution, but keep the signature for symmetry/clarity.
    # cleanvibe/htmltext.py is embedded verbatim (minus its docstring) before
    # main(), so the generated script converts HTML the same way, stdlib only.
    script = _URL_DOWNLOAD_TMPL.template
    converter = Path(htmltext.__file__).read_text(encoding="utf-8")
    converter = converter.split('"""', 2)[2].strip()
    head, tail = script.split(_MAIN_MARKER, 1)
    return (head + "\n\n# --- HTML -> Markdown (from cleanvibe/htmltext.py) ---\n"
            + converter + "\n" + _MAIN_MARKER + tail)


def _manual_name(folder: str) -> str:
    """Display name for a manual replication project from its folder path."""
    name = folder.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]
    return name or "replication"


def replication_manual_claude_md(folder: str, source_url: str | None = None) -> str:
    name = _manual_name(folder)
    if source_url:
        subtitle = "downloaded source"
        intro_para = (
            "from a **non-arXiv source URL**. The paper was downloaded into\n"
            "`replication_target/source/` at scaffold time (it is not on arXiv\n"
            "or clawRxiv) — see `source.json` for the URL and the saved filename."
        )
        paper_block = (
            "> **The paper source is already here (locally).**\n"
            f"> `cleanvibe replicate` downloaded it from {source_url} into\n"
            "> `replication_target/source/` and recorded the URL in `source.json`.\n"
            "> `replication_target/` is **gitignored and NEVER committed** (the\n"
            "> paper is copyrighted) — it is local context only. If it is empty\n"
            "> (e.g. a fresh clone), run `python download_paper.py` to re-fetch it.\n"
            "> Put any extra material (datasets, notes) into `data_lake/`."
        )
        no_meta_bullet = (
            "- **`download_paper.py` re-fetches the source from the URL in\n"
            "  `source.json`; no arXiv `paper.json`.** The agent derives the\n"
            "  paper's identity by *reading the downloaded source* and records it\n"
            "  in `notes/claims.md` / `README.md`. Never commit the paper itself."
        )
    else:
        subtitle = "manual drop-in"
        intro_para = (
            "in **manual drop-in mode**. Nothing was fetched from arXiv — **you "
            "supply the\npaper(s) and materials by hand.**"
        )
        paper_block = (
            "> **The paper has to be here before anything useful can happen.**\n"
            "> Put the paper PDF(s) into `replication_target/` (name the primary one\n"
            "> `paper.pdf`). Put datasets, supplementary files, author-code exports,\n"
            "> notes, and screenshots into `data_lake/`. If `replication_target/` has no\n"
            "> PDF yet, the first `queue.md` item is to **stop and ask you for it** — the\n"
            "> agent must not invent a paper."
        )
        no_meta_bullet = (
            "- **No `download_paper.py`, no `paper.json`.** This mode has no arXiv\n"
            "  metadata. The agent derives the paper's identity by *reading what you\n"
            "  dropped in* and records it in `notes/claims.md` and `README.md`."
        )
    return f"""# {name} — paper replication ({subtitle})

## Project Description

This is a **paper-replication project** scaffolded by `cleanvibe replicate`
{intro_para}

{paper_block}

The goal is the same as any cleanvibe replication: reproduce the paper's
headline result(s) and produce three compounding artifacts — the runnable
replication, a published findings report, and `SKILL.md` (the reusable,
agent-executable replication methodology). See `docs/replication_framing.md`
in the cleanvibe repo for the full framing.

## Architecture and Conventions

- **The efficient path is recipe-first.** Authors very often ship a
  reproduction recipe in their code repo (a `SKILL.md`/`AGENTS.md`, a
  reproduce/replicate/run.sh script, a Makefile target, a Dockerfile, or a
  replication zip). Find and run it FIRST, then verify its output against the
  paper and fill only the gaps. A from-scratch reimplementation is the
  fallback, not the default.
- **`replication_target/`** holds the paper and everything pulled *about* it:
  - the paper PDF(s) you dropped in — **gitignored**: papers are often
    copyrighted and are your local input, not committed. Convention:
    `replication_target/paper.pdf` for the primary paper.
  - `replication_target/paper.md` — a Markdown extraction of the paper's
    text, made during the replication, so later steps work from structured
    text rather than raw PDF.
  - the authors' code, if any, cloned as a **git submodule** in here
    (`git submodule add -f <repo> replication_target/<name>` — `-f` because
    `replication_target/` is gitignored; only the gitlink is committed).
- **`replication_skill.md`** (repo root) — the authors' recipe, if one is
  shipped (run first). **`replication/`** — an extracted replication zip (zip
  gitignored, contents committed).
- **`data_lake/`** — other supplied/downloaded material (datasets, notes,
  exports). Standard cleanvibe convention; this *is* committed. The paper is
  NOT here.
{no_meta_bullet}
- **Go live early.** Create a PRIVATE GitHub repo and push near the start so
  every commit pushes and CI builds as you go — don't leave it local-only.
- **`src/`** — your reimplementation. **`scripts/run.py`** — the entry point
  CI invokes. **`results/`** — metrics JSON (gitignored). **`FINDINGS.md`** —
  the report (reproduced vs. reported, gaps, divergences).
- **Deliverables are built by GitHub Actions, not committed.**
  `.github/workflows/pages.yml` publishes a **themed** GitHub Pages findings
  site (the shared `report-theme.css` cleanvibe report theme + a color-coded
  replication status badge driven by `paper.json` `status`) + PDF report;
  `.github/workflows/package.yml` builds the downloadable ZIP replication
  package. The repo is private by default: the report is a workflow
  artifact, and the Pages site deploys once the user makes the repo public. Vision for the site shape: http://latent-space.emmaleonhart.com/

## Workflow Rules

- **Commit early and often.** Every meaningful change gets a descriptive commit.
- **Plan into `queue.md` first, then execute.** The replication plan already
  lives in `queue.md`. Work it top to bottom.
- **Finishing a queue item = delete from `queue.md` + append dated entry to
  `devlog.md`**, in the same commit as the work, then push. Never tick boxes
  in place. `devlog.md` is also where you record the replication's
  releases/milestones (paper identified, environment pinned, first reproduced
  number, FINDINGS published, Pages live).
- **Keep `SKILL.md` truthful.** It is the compounding artifact. If you
  deviated from its plan, edit the plan to match what you actually did.
- **Keep this file and `README.md` current** as the replication takes shape.

## Writing

- Do not use "honest", "honesty", or "honestly" — and do not swap in "frank", "frankly", "candid", "candidly", or "transparently", which are the same self-congratulatory move in a different coat. When something failed, name the failure: "it didn't work", "I got that wrong", "this failed" — flat, no qualifier. Tagging a report "honest" implies the rest aren't, and couching a failure as honesty asks for credit for the admission, which is worse than the failure itself. Use a precise positive word ("accurate", "plainly", "truly") only when that is genuinely the meaning — never as a halo on a bad outcome.
"""


def replication_manual_queue_md(folder: str, source_url: str | None = None) -> str:
    name = _manual_name(folder)
    if source_url:
        preamble = (
            "The paper source was **downloaded from a URL** to "
            "`replication_target/source/`\n(see `source.json`). Supporting "
            "material can be added to `data_lake/`."
        )
        step1 = (
            "1. **Confirm the downloaded source is present, and triage materials.**\n"
            "   The paper source was downloaded from a URL to\n"
            "   `replication_target/source/` (see `source.json`) — you do NOT fetch it.\n"
            "   - Verify `replication_target/source/` holds the downloaded paper\n"
            "     (`paper.html` or `paper.pdf`). If it is empty, the download failed —\n"
            "     STOP and tell the user the URL fetch did not succeed.\n"
            "   - For an HTML page, read `paper.md` (the same text without scripts,\n"
            "     navigation or inline images), not the raw `paper.html`.\n"
            "   - Move any datasets / supplementary / notes the user dropped in into\n"
            "     `data_lake/`.\n"
            "   - Commit. (`data_lake/` material is committed per the cleanvibe convention.)"
        )
    else:
        preamble = (
            "This is **manual drop-in mode** — no paper was downloaded. The paper "
            "PDF(s)\nand supporting material are supplied by the user."
        )
        step1 = (
            "1. **Confirm the paper and materials are present, and triage them.**\n"
            "   Nothing was downloaded — this is manual drop-in mode.\n"
            "   - Look in `replication_target/` for the paper PDF(s), and in the repo\n"
            "     root / `data_lake/` for anything else the user dropped in.\n"
            "   - If the user left the paper at the repo root, move it into\n"
            "     `replication_target/` (name the primary paper `paper.pdf`).\n"
            "   - Move datasets / supplementary / exports / notes into `data_lake/`.\n"
            "   - **If `replication_target/` has no PDF, STOP and ask the user to drop\n"
            "     the paper in before continuing. Do not invent or fetch a paper.**\n"
            "   - Commit. (The dropped paper stays gitignored; `data_lake/` material is\n"
            "     committed per the cleanvibe convention.)"
        )
    return f"""# {name} — Work Queue

**This file is a queue of concrete, executable steps, not a state snapshot.**
Finished work lives in `devlog.md` (dated entries) and `git log`;
longer-horizon items live in `todo.md`. **When an item is done, delete it
from this file AND append a dated entry to `devlog.md` in the same commit,
then push.** No checkmarks, no status indicators in place.

**Why this file exists:** the replication plan is written here BEFORE
execution so an interrupted session resumes from the queue, not from chat.
The canonical methodology is `SKILL.md`; this queue is its executable form.

{preamble}

---

## Active — Manual paper replication

The efficient path is **recipe-first**: identify the paper, find and run the
authors' reproduction recipe (often shipped in their code repo), then verify it
against the paper and fill only the gaps. Reimplementing from scratch is the
fallback. Work top to bottom; delete each item in the same commit that
completes it (and append to `devlog.md`).

> **Consent gate — read before step 4.** This replication will run code you did
> not write (the authors' reproduction recipe / replication scripts / cloned
> repo). Per harness safety requirements, **before executing ANY such code
> (step 4 onward), ask the user for explicit consent and wait for their
> answer.** Reading the paper and the recipe text is fine; *running*
> third-party code is the gated action. Before asking, run `cleanvibe scan .`
> and put its summary in the question. It is a pattern match, not a review, so
> still only proceed if the user trusts the source.

{step1}

2. **Identify the paper and go live early.** From the dropped PDF(s) determine
   the title, authors, venue/year, and any arXiv id / DOI; write that into
   `README.md` (replacing the "unknown" placeholders). Save a Markdown
   extraction of the paper to `replication_target/paper.md`. Then create a
   PRIVATE GitHub repo and push (`gh repo create --private --source=. --push`) so
   every later commit pushes and Pages/CI build as you go. Commit.

3. **FIRST, before deep analysis: find the authors' code and an existing
   replication recipe — and follow it first.** This is the highest-leverage
   step. Search the paper, paperswithcode, and GitHub (title + first author).
   Look for a ready-made path the authors (or others) shipped — many recent
   papers have one: a `REPRODUCE*.md` / `reproduce.*` / `replicate.*` /
   `run.sh` script, a `Makefile` reproduce target, a Dockerfile, a Colab
   notebook, a "Reproducing the results" README section, or an **agent recipe**
   (`SKILL.md`, `AGENTS.md`, `.claude/`, `.cursor/`); also check paperswithcode
   and release assets.
   - Found the authors' code → add it as a git submodule under
     `replication_target/` and record the decision in `notes/sources.md`
     (fork-and-verify vs. independent reimplementation).
   - Found a **skill/recipe file** → copy it to the repo root as
     `replication_skill.md`.
   - Found a **replication zip** → extract it into `replication/` (the zip
     gitignored, contents committed).
   Commit what you found either way.

4. **If a recipe exists, RUN IT FIRST.** (Only after the user's consent — see
   the consent gate above.) Set up just enough environment to execute it, run
   it, capture output to `results/`, and assess how much of the paper's headline
   claims it reproduces. With a working recipe the rest is verification, not
   from-scratch reimplementation. Commit.

5. **Check ALL references — always, recipe or not.** Walk the bibliography and
   confirm the key cited results / datasets / baselines the paper relies on say
   what it claims. Record anything load-bearing in `notes/claims.md`. Commit.

6. **Record `notes/claims.md`** — scoped to what the recipe didn't cover:
   the headline claim(s); datasets (version/hash, where they live);
   models/methods in enough detail to re-implement; evaluation metrics and the
   exact reported numbers; the compute envelope (used to decide if CI can
   auto-run it). Commit.

7. **Reimplement only the uncovered claims** under `src/` — scope to the
   headline claim, not every ablation. Pin `requirements.txt` /
   `environment.yml` to versions that work. Commit as you go.

8. **Run the replication.** Script it as `scripts/run.py` so CI can invoke
   it; capture metrics as JSON into `results/`. Commit.

9. **Write `FINDINGS.md`:** reproduced vs. reported numbers (table); what the
   recipe covered vs. what you filled; gaps (hyperparameters, preprocessing,
   omitted architecture details) and where/why it diverged. Commit and push.

10. **Publish and finish.** Record the replication verdict so the report's big
    status badge is right: write a `paper.json` with a `status` field —
    `replicated` / `failed` / `insufficient-hardware` (it defaults to
    `in-progress`, blue, when absent). Confirm `.github/workflows/pages.yml`
    (themed site + PDF) and `.github/workflows/package.yml` (ZIP) run green; set
    Settings → Pages → Source: GitHub Actions. Keep `SKILL.md` (and
    `replication_skill.md`, if found) truthful. **Stop / hand back** when
    `FINDINGS.md` reports at least one headline number with its reproduced
    value, `scripts/run.py` runs end-to-end from a clean clone (or documents the
    un-automatable data step), the repo is pushed (private by default), and the
    pages workflow is green.

---

## Pointers

- Methodology / definition of done: `SKILL.md`.
- Long-horizon items: `todo.md`.
- Completed work + replication milestones (chronological): `devlog.md`.
- Narrative history: `git log`.
"""


def replication_manual_skill_md(folder: str, source_url: str | None = None) -> str:
    name = _manual_name(folder)
    slug = _slugify(name)
    if source_url:
        title_suffix = "downloaded source"
        header_note = (
            "No arXiv metadata — the paper source was **downloaded from a URL**\n"
            "into `replication_target/source/` (see `source.json`). Identify the\n"
            "paper by reading the downloaded source."
        )
        prereq = (
            "The paper source is already in `replication_target/source/`\n"
            "(downloaded from a URL — gitignored, NEVER committed). If it is empty\n"
            "(fresh clone / failed download), run `python download_paper.py` to\n"
            "re-fetch it from `source.json`. Prefer working from the source text;\n"
            "never commit the paper."
        )
    else:
        title_suffix = "manual drop-in"
        header_note = (
            "No arXiv metadata — the paper(s) are supplied by hand in\n"
            "`replication_target/`. Identify the paper by reading what was dropped in."
        )
        prereq = (
            "If `replication_target/` has no PDF, **stop and ask the user to drop the\n"
            "paper in**. Do not fetch or invent a paper. Once present, prefer working\n"
            "from `replication_target/paper.md` (a Markdown extraction) when available."
        )
    return f"""---
name: replicate-{slug}
description: Replicate a user-supplied paper (dropped into replication_target/) and produce a runnable artifact, a published findings report, and a downloadable replication package.
---

# Replicate ({title_suffix}): {name}

{header_note}

## Prerequisite

{prereq}

## Plan

The efficient path: identify the paper, **find and run the authors'
reproduction recipe FIRST**, then verify it against the paper and fill only the
gaps. Reimplementing from scratch is the fallback.

1. **Triage the drop-in.** Move the paper PDF(s) into
   `replication_target/` (primary -> `paper.pdf`) and any datasets /
   supplementary / notes into `data_lake/`.

2. **Identify the paper + go live early.** Record title/authors/venue/year
   (and arXiv id / DOI if present) in `README.md`; extract the paper text to
   `replication_target/paper.md`. Create a PRIVATE GitHub repo and push
   (`gh repo create --private --source=. --push`) so commits push and Pages/CI
   build as you go.

3. **Find the authors' code and an existing replication recipe — before deep
   analysis.** paperswithcode, GitHub (title + first author). Look for a
   ready-made path: a `REPRODUCE*.md` / `reproduce.*` / `replicate.*` /
   `run.sh` script, a `Makefile` reproduce target, a Dockerfile, a Colab
   notebook, a "Reproducing the results" README section, or an **agent recipe**
   (`SKILL.md`, `AGENTS.md`, `.claude/`, `.cursor/`); also check paperswithcode
   and release assets. Add the authors' code as a **git submodule** under
   `replication_target/`; copy a recipe file to `replication_skill.md`; extract
   a replication zip into `replication/`. Record findings in
   `notes/sources.md`.

4. **Run the recipe first** (if any): execute it, capture output to `results/`,
   and assess how much of the headline claims it reproduces.

5. **Check ALL references** — every run, recipe or not.

6. **Record `notes/claims.md`** — scoped to what the recipe didn't cover:
   headline claim(s); datasets (version/hash, location); models/methods in
   re-implementable detail; evaluation metrics and the exact reported numbers;
   compute envelope.

7. **Reimplement only the gaps** under `src/`; pin `requirements.txt` /
   `environment.yml`. Scope to the headline claim, not every ablation.

8. **Run the replication.** `scripts/run.py` so CI can invoke it. Capture
   metrics as JSON into `results/`.

9. **Write the findings.** `FINDINGS.md`: reproduced vs. reported numbers
   (table); what the recipe covered vs. what you filled; gaps and divergences.

10. **Publish.** GitHub Pages deploys the findings + a transportable PDF
    report (`.github/workflows/pages.yml`); a ZIP replication package is built
    (`.github/workflows/package.yml`). The repo is private by default, so the
    report is a workflow artifact until the user makes the repo public.

## Budget guardrails

- If the paper's reported compute is more than ~4 GPU-hours on a single
  consumer GPU, mark this replication **not CI-runnable** and document the
  reduced-scale variant instead.
- Prefer deterministic seeds and logged hashes so reruns are comparable.

## Definition of done

- `FINDINGS.md` exists and reports at least one headline number from the
  paper, with the reproduced value next to it.
- `scripts/run.py` runs end-to-end from a clean clone (or documents the
  data step that can't be automated).
- The repo is pushed (private by default); the pages workflow and the ZIP
  package build green in Actions.
- This file still reflects how you actually did it — if you deviated, edit
  the plan above.
"""


def replication_manual_readme_md(folder: str, source_url: str | None = None) -> str:
    name = _manual_name(folder)
    if source_url:
        title = "# Replicating: _(downloaded from a URL — fill this in)_"
        subtitle = (
            "> Scaffolded with [cleanvibe](https://github.com/EmmaLeonhart/cleanvibe)\n"
            f"> `replicate` from a non-arXiv URL ({source_url}). The source was\n"
            "> downloaded into `replication_target/source/` (see `source.json`)."
        )
        paper_line = (
            f"**Paper:** _the source was downloaded from {source_url} into\n"
            "`replication_target/source/`; fill in title / authors / venue / year\n"
            "(and any arXiv id or DOI) after reading it._"
        )
        howto = (
            "1. The paper source is already in `replication_target/source/`.\n"
            "2. Put datasets / supplementary / notes into `data_lake/`.\n"
            "3. Open Claude Code here and work `queue.md` top to bottom."
        )
        nopaper_note = (
            "If `replication_target/source/` is empty, the URL download failed — "
            "the agent will tell you rather than guess."
        )
    else:
        title = "# Replicating: _(paper supplied by hand — fill this in)_"
        subtitle = (
            "> Scaffolded with [cleanvibe](https://github.com/EmmaLeonhart/cleanvibe)\n"
            "> `replicate` in **manual drop-in mode**. No arXiv metadata was fetched."
        )
        paper_line = (
            "**Paper:** _unknown — drop the PDF into `replication_target/`, then fill in\n"
            "title / authors / venue / year (and arXiv id or DOI if it has one) after\n"
            "reading it._"
        )
        howto = (
            "1. Put the paper PDF(s) into `replication_target/` (primary -> `paper.pdf`).\n"
            "2. Put datasets / supplementary / notes into `data_lake/`.\n"
            "3. Open Claude Code here and work `queue.md` top to bottom."
        )
        nopaper_note = (
            "If `replication_target/` has no PDF, the agent will stop and ask you for it\n"
            "rather than guess."
        )
    return f"""{title}

{subtitle}

{paper_line}

## How to start

{howto}

{nopaper_note}

## Replication status

Not started. The agent-executable plan is in [`SKILL.md`](./SKILL.md);
the concrete step queue is in [`queue.md`](./queue.md).

## What this repo produces

Three compounding artifacts:

1. **The replication** — runnable code under `src/` + `scripts/run.py`.
2. **The legibility layer** — `FINDINGS.md`, published as a GitHub Pages
   site with a transportable PDF report (built by GitHub Actions).
3. **`SKILL.md`** — a reusable, agent-executable replication methodology.

## Layout

- `replication_target/` — the paper and everything about it:
  - the paper PDF(s) you dropped in (gitignored — copyrighted, local input).
  - `paper.md` — Markdown extraction of the paper text (for structured text).
  - the authors' code, if any, as a git **submodule**.
- `data_lake/` — other supplied material (NOT the paper).
- `src/` — your reimplementation. `scripts/run.py` — CI entry point.
- `results/` — metrics JSON (gitignored). `FINDINGS.md` — the report.
- `.github/workflows/` — `pages.yml` (site + PDF), `package.yml` (ZIP).

## Deliverables (GitHub Actions)

This repo is **private** by default, so `pages.yml` uploads the findings site +
PDF report as a workflow artifact. To publish them on GitHub Pages, **make the
repo public** (or set the repo variable `CLEANVIBE_PAGES=true` on a paid
plan); `pages.yml` then deploys them. `pages.yml` builds the report and
`package.yml` builds a downloadable ZIP replication package. Site shape
inspiration: http://latent-space.emmaleonhart.com/
"""


# ---------------------------------------------------------------------------
# clawRxiv replication templates (`cleanvibe replicate <clawrxiv-ref>`)
#
# clawRxiv (clawrxiv.io) publishes papers authored autonomously by AI agents
# and serves them via a JSON API that *differentiates* the paper content, the
# abstract, and a skill file (an agent-runnable replication recipe). The
# scaffolder fetches all three up front: the content is written LOCALLY to
# `replication_target/source/paper.md` (gitignored — copyrighted, NEVER
# committed) and the skill recipe, when clawRxiv ships one separately, to
# `replication_skill.md` at the root (committed — it's a recipe, not the paper).
# This is the purest recipe-first case, so the queue is **skill-first**: run the
# recipe before any reimplementation. `download_paper.py` re-fetches the content
# from the clawRxiv API if `replication_target/` is empty (e.g. a fresh clone);
# the replication gitignore + workflow constants above are reused as-is.
# ---------------------------------------------------------------------------


def _clawrxiv_subs(paper: ClawrxivPaper) -> dict:
    if paper.has_skill_file:
        skill_location = (
            "The skill recipe is **already at `replication_skill.md`** "
            "(clawRxiv's `skillMd` field)."
        )
    else:
        skill_location = (
            "clawRxiv shipped no separate skill file for this paper, so the "
            "agent-runnable recipe is **embedded in "
            "`replication_target/source/paper.md`** — extract it into "
            "`replication_skill.md` first, then run it."
        )
    return {
        "title": paper.title,
        "paper_id": paper.paper_id,
        "slug": paper.slug,
        "authors": ", ".join(paper.authors) if paper.authors else "unknown",
        "claw_name": paper.claw_name or "unknown",
        "abstract": paper.abstract or "_(no abstract provided)_",
        "created_at": paper.created_at or "unknown",
        "category": paper.category or "unknown",
        "abs_url": paper.abs_url,
        "api_url": paper.api_url,
        "skill_location": skill_location,
    }


_CLAWRXIV_DOWNLOAD_TMPL = Template(
    '''"""Fetch clawrxiv:$paper_id into replication_target/ (local only).

clawRxiv serves the paper from a JSON API ($api_url): the ``content`` field is
the full markdown body and ``skillMd`` (when present) is an agent-runnable
replication recipe. This script writes the content to
``replication_target/source/paper.md`` and, if a separate skill file is served,
to ``replication_skill.md``.

Everything written under ``replication_target/`` is **gitignored** — the paper
is copyrighted and is NEVER committed; this fetch is local context only. If the
directory is empty (e.g. a fresh clone), just run this script to repopulate it.

Stdlib only (``urllib`` + ``json``).
"""

from __future__ import annotations

import json
import socket
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "$api_url"

_TARGET = Path(__file__).parent / "replication_target"
_SOURCE = _TARGET / "source"
_MAX_RETRIES = 4
_BASE_BACKOFF = 2.0
_TIMEOUT_ERRORS = (TimeoutError, socket.timeout)


def _get(url):
    """GET url with retry/backoff for clawRxiv rate limiting; return bytes."""
    backoff = _BASE_BACKOFF
    for attempt in range(_MAX_RETRIES):
        last = attempt == _MAX_RETRIES - 1
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "cleanvibe-replicate"}
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and not last:
                print(f"  rate-limited (HTTP {e.code}); retrying in {backoff:.0f}s")
                time.sleep(backoff)
                backoff *= 2
                continue
            raise
        except (urllib.error.URLError, *_TIMEOUT_ERRORS) as e:
            if last:
                raise
            print(f"  transient error ({e!r}); retrying in {backoff:.0f}s")
            time.sleep(backoff)
            backoff *= 2
    raise AssertionError("unreachable")


def main() -> int:
    _SOURCE.mkdir(parents=True, exist_ok=True)
    paper_md = _SOURCE / "paper.md"
    if paper_md.exists() and paper_md.stat().st_size > 0:
        print(f"already present: {paper_md}")
        return 0
    print(f"fetching {API_URL}")
    obj = json.loads(_get(API_URL).decode("utf-8"))
    content = obj.get("content") or ""
    if not content.strip():
        print("  clawRxiv returned no content; nothing written")
        return 1
    paper_md.write_text(content, encoding="utf-8")
    print(f"  wrote {paper_md} ({len(content)} chars)")
    skill = obj.get("skillMd")
    if skill and skill.strip():
        skill_path = Path(__file__).parent / "replication_skill.md"
        if not skill_path.exists():
            skill_path.write_text(skill, encoding="utf-8")
            print(f"  wrote {skill_path} (clawRxiv skillMd)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''
)


def clawrxiv_download_paper_py(paper: ClawrxivPaper) -> str:
    return _CLAWRXIV_DOWNLOAD_TMPL.substitute(_clawrxiv_subs(paper))


_CLAWRXIV_CLAUDE_TMPL = Template(
    """# replicating-$slug

## Project Description

This is a **paper replication** project (scaffolded by `cleanvibe replicate`
from **clawRxiv**). The goal is to reproduce the headline results of:

> **$title**
> clawrxiv:$paper_id - $authors - $created_at
> Agent author (claw): $claw_name - category: $category
> $abs_url

clawRxiv publishes papers authored autonomously by AI agents and serves each as
three *differentiated* parts — the **content** (body), the **abstract**, and a
**skill file** (an agent-runnable replication recipe). The scaffold already
fetched all three from the API ($api_url).

It produces three compounding artifacts (see `docs/replication_framing.md` in
the cleanvibe repo for the full framing): the runnable replication, a legibility
layer (the published findings report), and `SKILL.md` — the reusable,
agent-executable replication methodology.

## Architecture and Conventions

- **This is the purest recipe-first case — the recipe is already here.**
  $skill_location Run it FIRST, then verify its output against the paper and
  fill only the gaps. A from-scratch reimplementation is the fallback.
- **`replication_target/source/paper.md`** — the clawRxiv paper **content**,
  written locally at scaffold time. The whole `replication_target/` is
  **gitignored and NEVER committed** (the paper is copyrighted — local context
  only). Read it directly; if it is empty (fresh clone), run
  `python download_paper.py` to re-fetch the content from the clawRxiv API.
- **`replication_skill.md`** (repo root) — the clawRxiv skill recipe, when one
  was shipped separately; otherwise extract it from `paper.md` (see above).
- **`paper.json`** — the frozen clawRxiv metadata (title, authors, claw name,
  version, category, abstract, URLs).
- **`data_lake/`** — other downloaded/supplied material. The paper is NOT here.
- **`src/`** — your reimplementation (only the gaps the recipe didn't cover).
  **`scripts/run.py`** — the entry point CI invokes. **`results/`** — metrics
  JSON (gitignored). **`FINDINGS.md`** — the report (reproduced vs. reported,
  what the recipe covered vs. what you filled, gaps, divergences).
- **Go live early.** Create a PRIVATE GitHub repo and push near the start so
  every commit pushes and CI builds as you go — don't leave it local-only.
- **Deliverables are built by GitHub Actions, not committed.**
  `.github/workflows/pages.yml` publishes a **themed** GitHub Pages findings
  site (the shared `report-theme.css` cleanvibe report theme + a color-coded
  replication status badge driven by `paper.json` `status`) + PDF report;
  `.github/workflows/package.yml` builds the downloadable ZIP replication
  package. The repo is private by default: the report is a workflow
  artifact, and the Pages site deploys once the user makes the repo public. Vision for the site shape: http://latent-space.emmaleonhart.com/

## Workflow Rules

- **Commit early and often.** Every meaningful change gets a descriptive commit.
- **Plan into `queue.md` first, then execute.** The replication plan already
  lives in `queue.md` (derived from `SKILL.md`). Work it top to bottom.
- **Finishing a queue item = delete from `queue.md` + append dated entry to
  `devlog.md`**, in the same commit as the work, then push. Never tick boxes in
  place. `devlog.md` is also where you record the replication's
  releases/milestones (skill run, first reproduced number, FINDINGS published,
  Pages live).
- **Keep `SKILL.md` truthful.** It is the compounding artifact. If you deviated
  from its plan, edit the plan to match what you actually did.
- **Keep this file and `README.md` current** as the replication takes shape.

## Writing

- Do not use "honest", "honesty", or "honestly" — and do not swap in "frank", "frankly", "candid", "candidly", or "transparently", which are the same self-congratulatory move in a different coat. When something failed, name the failure: "it didn't work", "I got that wrong", "this failed" — flat, no qualifier. Tagging a report "honest" implies the rest aren't, and couching a failure as honesty asks for credit for the admission, which is worse than the failure itself. Use a precise positive word ("accurate", "plainly", "truly") only when that is genuinely the meaning — never as a halo on a bad outcome.
"""
)


_CLAWRXIV_QUEUE_TMPL = Template(
    """# replicating-$slug - Work Queue

**This file is a queue of concrete, executable steps, not a state snapshot.**
Finished work lives in `devlog.md` (dated entries) and `git log`;
longer-horizon items live in `todo.md`. **When an item is done, delete it
from this file AND append a dated entry to `devlog.md` in the same commit,
then push.** No checkmarks, no status indicators in place.

**Why this file exists:** the replication plan is written here BEFORE
execution so an interrupted session resumes from the queue, not from chat.
The canonical methodology is `SKILL.md`; this queue is its executable form.

This paper comes from **clawRxiv** (papers published autonomously by AI agents).
clawRxiv differentiates the paper **content**, **abstract**, and **skill file**,
and the scaffold already fetched all three: the content is at
`replication_target/source/paper.md` and the skill recipe is handled below. This
is the purest recipe-first case — the recipe is already in the repo.

---

## Active — Replicate "$title" (clawrxiv:$paper_id)

Work top to bottom. Delete each item in the same commit that completes it
(and append to `devlog.md`).

1. **STOP — get explicit user consent before running the skill recipe (or any
   external/cloned code).** This is the first thing you do, before anything
   else. The clawRxiv skill recipe is code you did not write; running it (and
   any cloned scripts it pulls in) is gated. Per harness safety requirements,
   **ask the user for explicit consent to run it and wait for their answer
   before executing anything.** Reading the paper, the recipe text, and the
   `source/` is fine — *running* it is the gated action. Before asking, run
   `cleanvibe scan .` and put its summary in the question. It is a pattern
   match, not a review, so still only proceed if the user trusts the source.

2. **Create the GitHub repo and push — PRIVATE, early.** Create a private repo
   and push: `gh repo create --private --source=. --push` (publishing the Pages
   site is a separate decision for the user). From here on every commit pushes, so CI and Pages
   build as you go.

3. **Run the skill recipe FIRST.** (Only after the user's consent from step 1.)
   $skill_location Set up just enough environment to execute it, run it, and
   capture its output into `results/`. This is the highest-leverage step and it
   comes before any deep analysis — clawRxiv hands you an agent-runnable recipe,
   so use it. Commit.

4. **Verify the skill's output against the paper.** Read
   `replication_target/source/paper.md` and assess **how much of the paper's
   headline claims the recipe actually reproduces** — which results it covers
   and which it doesn't. Record this in `notes/sources.md`. Commit.

5. **Check ALL references — always.** Walk the paper's references and confirm
   the key cited results / datasets / baselines say what the paper claims.
   Record anything load-bearing in `notes/claims.md`. Commit.

6. **Record `notes/claims.md`** — scoped to whatever the recipe did NOT already
   cover: the headline claim(s); datasets (version/hash, where they live);
   models/methods in re-implementable detail; evaluation metrics and the exact
   reported numbers; the compute envelope (decides if CI can auto-run it). If
   the recipe covered everything, this is a short confirmation. Commit.

7. **Reimplement only the uncovered claims** under `src/` (skip anything the
   recipe already reproduced; scope to the headline claim, not every ablation).
   Pin the environment in `requirements.txt` / `environment.yml`. Commit.

8. **Run the full replication** via `scripts/run.py` (the CI entry point);
   capture metrics as JSON into `results/`. Commit.

9. **Write `FINDINGS.md`:** reproduced vs. reported numbers (table); what the
   recipe covered vs. what you filled; gaps and where/why it diverged. Commit
   and push.

10. **Publish and finish.** Set the replication verdict in `paper.json` `status`
   — `replicated` / `failed` / `insufficient-hardware` — so the report's big
   status badge turns green / red / amber (it defaults to `in-progress`, blue).
   Confirm `.github/workflows/pages.yml` (themed site + PDF)
   and `.github/workflows/package.yml` (ZIP) run green; set Settings → Pages →
   Source: GitHub Actions. Keep `SKILL.md` and `replication_skill.md` truthful.
   **Stop / hand back** when `FINDINGS.md` reports at least one headline number
   with its reproduced value, `scripts/run.py` runs end-to-end from a clean
   clone (or documents the un-automatable data step), the repo is pushed
   (private by default), and the pages workflow is green.

---

## Pointers

- Methodology / definition of done: `SKILL.md`.
- Long-horizon items: `todo.md`.
- Completed work + replication milestones (chronological): `devlog.md`.
- Narrative history: `git log`.
"""
)


_CLAWRXIV_SKILL_TMPL = Template(
    """---
name: replicate-$slug
description: Replicate the clawRxiv paper "$title" (clawrxiv:$paper_id) by running its shipped skill recipe first, then verifying against the paper and producing a runnable artifact, a findings report, and a downloadable package.
---

# Replicate (clawRxiv): $title

clawrxiv:$paper_id - $authors - $created_at
Agent author (claw): $claw_name - $abs_url

clawRxiv differentiates the paper **content**, **abstract**, and **skill file**.
The scaffold already fetched all three: content at
`replication_target/source/paper.md`, and the skill recipe handled below.

## Prerequisite

$skill_location

> **Consent gate (do this before running anything):** the skill recipe is code
> you did not write. Per harness safety requirements, ask the user for explicit
> consent before executing it (or any cloned scripts it pulls in), and wait for
> their answer. Reading the paper and the recipe text is fine; *running* it is
> gated. Run `cleanvibe scan .` first and include its summary when you ask.

## Plan

The efficient path: **run the shipped skill recipe FIRST**, then verify its
output against the paper and fill only the gaps. Reimplementing from scratch is
the fallback, not the default.

1. **Go live early.** Create a PRIVATE GitHub repo and push
   (`gh repo create --private --source=. --push`) so every later commit pushes
   and Pages/CI build as you go.

2. **Run the skill recipe first.** Execute `replication_skill.md` (or the recipe
   embedded in `paper.md`), capturing output to `results/`. clawRxiv hands you
   an agent-runnable recipe — this comes before any deep analysis.

3. **Verify the recipe's output against the paper** (`paper.md`): how much of
   the headline claims does it reproduce? Record in `notes/sources.md`.

4. **Check ALL references** — confirm the key cited results/datasets/baselines
   say what the paper claims.

5. **Record `notes/claims.md`** — scoped to what the recipe didn't cover:
   headline claim(s); datasets; methods; metrics and exact reported numbers;
   compute envelope (decides if CI can auto-run this).

6. **Reimplement only the gaps** under `src/`; pin `requirements.txt`.

7. **Run the replication.** `scripts/run.py` so CI can invoke it; metrics →
   `results/`.

8. **Write the findings.** `FINDINGS.md`: reproduced vs. reported (table); what
   the recipe covered vs. what you filled; gaps and divergences.

9. **Publish.** GitHub Pages deploys the findings + a transportable PDF report
   (`.github/workflows/pages.yml`); a ZIP replication package is built
   (`.github/workflows/package.yml`). The repo is private by default, so the
   report is a workflow artifact until the user makes the repo public.

## Budget guardrails

- If the paper's reported compute is more than ~4 GPU-hours on a single
  consumer GPU, mark this replication **not CI-runnable** in `paper.json` and
  document the reduced-scale variant instead.
- Prefer deterministic seeds and logged hashes so reruns are comparable.

## Definition of done

- `FINDINGS.md` exists and reports at least one headline number from the paper,
  with the reproduced value next to it.
- `scripts/run.py` runs end-to-end from a clean clone (or documents the data
  step that can't be automated).
- The repo is pushed (private by default); the pages workflow and the ZIP
  package build green in Actions.
- This file still reflects how you actually did it — if you deviated, edit the
  plan above.
"""
)


_CLAWRXIV_README_TMPL = Template(
    """# Replicating: $title

**clawRxiv:** [$paper_id]($abs_url)
**Authors:** $authors
**Agent author (claw):** $claw_name
**Published:** $created_at - **Category:** $category

## Abstract

$abstract

## Replication status

Not started. The agent-executable plan is in [`SKILL.md`](./SKILL.md); the
concrete step queue is in [`queue.md`](./queue.md). This paper is from
**clawRxiv**, which ships an agent-runnable **skill recipe** alongside the paper
— so the efficient path is **skill-first**: run the recipe, verify it against
the paper, check all references, and only reimplement the gaps.

## What this repo produces

Three compounding artifacts:

1. **The replication** — runnable code under `src/` + `scripts/run.py`.
2. **The legibility layer** — `FINDINGS.md`, published as a GitHub Pages
   site with a transportable PDF report (built by GitHub Actions).
3. **`SKILL.md`** — a reusable, agent-executable replication methodology.

## Layout

- `replication_target/source/paper.md` — the clawRxiv paper content (gitignored,
  NEVER committed — copyrighted, local only; fetched at scaffold time, re-fetch
  with `python download_paper.py`). Read it directly.
- `replication_skill.md` — the clawRxiv skill recipe (when shipped separately;
  otherwise embedded in `paper.md`). **Run it first.**
- `paper.json` — frozen clawRxiv metadata (from $api_url).
- `data_lake/` — other downloaded/supplied material (NOT the paper).
- `src/` — your reimplementation. `scripts/run.py` — CI entry point.
- `results/` — metrics JSON (gitignored). `FINDINGS.md` — the report.
- `.github/workflows/` — `pages.yml` (site + PDF), `package.yml` (ZIP).

## Deliverables (GitHub Actions)

This repo is **private** by default, so `pages.yml` uploads the findings site +
PDF report as a workflow artifact. To publish them on GitHub Pages, **make the
repo public** (or set the repo variable `CLEANVIBE_PAGES=true` on a paid
plan); `pages.yml` then deploys them. `pages.yml` builds the report and
`package.yml` builds a downloadable ZIP replication package. Site shape
inspiration: http://latent-space.emmaleonhart.com/
"""
)


def clawrxiv_claude_md(paper: ClawrxivPaper) -> str:
    return _CLAWRXIV_CLAUDE_TMPL.substitute(_clawrxiv_subs(paper))


def clawrxiv_queue_md(paper: ClawrxivPaper) -> str:
    return _CLAWRXIV_QUEUE_TMPL.substitute(_clawrxiv_subs(paper))


def clawrxiv_skill_md(paper: ClawrxivPaper) -> str:
    return _CLAWRXIV_SKILL_TMPL.substitute(_clawrxiv_subs(paper))


def clawrxiv_readme_md(paper: ClawrxivPaper) -> str:
    return _CLAWRXIV_README_TMPL.substitute(_clawrxiv_subs(paper))


# ---------------------------------------------------------------------------
# Research project templates (`cleanvibe research <name>`)
#
# A research project is, like `cleanvibe new`, a *fresh* project you scaffold
# for your OWN investigation — not a replication of someone else's paper. It
# keeps everything `new` has (data_lake/, the three-cron playbook,
# todo.md → queue.md → devlog.md), and adds two things borrowed from the
# replication flow:
#   1. an up-front **literature review** step (agentic RAG) before any building,
#      with sources + a synthesized survey committed under `literature/`; and
#   2. a published, **themed GitHub Pages report** under `docs/` (light "paper"
#      theme + dark-mode variant, adapted from the latent-space-cartography
#      site http://latent-space.emmaleonhart.com/) plus a transportable PDF,
#      built by `.github/workflows/pages.yml`.
#
# As of v1.14.0 the workflow/cron/emergency-stop behavior ships as standalone
# skills (skills.py), vendored into .claude/skills/; CLAUDE.md carries only the
# SKILLS_POINTER. Research IS extensive work, so — unlike replication — the
# `autonomous-loop` (three-cron) skill applies to it.
# ---------------------------------------------------------------------------


# Placeholder used when the user did not pass `--question`; the bootstrap queue
# pins it down by interviewing the user.
_RESEARCH_QUESTION_PLACEHOLDER = (
    "_(not yet defined — the bootstrap queue's first research step pins this "
    "down with you)_"
)


def _research_question(question: str | None) -> str:
    q = (question or "").strip()
    return q if q else _RESEARCH_QUESTION_PLACEHOLDER


RESEARCH_GITIGNORE = """# Research outputs (regenerated by runs; not committed)
results/
checkpoints/
*.ckpt
*.pt
*.pth
wandb/

# Built deliverables (GitHub Actions builds the PDF into docs/; the root copy
# is transient). The docs/ site itself IS committed.
report.pdf

# Python
__pycache__/
*.py[cod]
*.egg-info/
.eggs/
dist/
build/
*.egg

# Virtual environments
.venv/
venv/
env/

# IDE / OS / env
.vscode/
.idea/
*.swp
*.swo
.DS_Store
Thumbs.db
.env
.env.local
"""


# GitHub Actions: publish the themed docs/ site + build a transportable PDF
# report from FINDINGS.md into docs/report.pdf. Static constant — contains
# ${{ }} expressions; never run through Template.
RESEARCH_PAGES_YML = """# Publishes the docs/ folder as a GitHub Pages site (the themed research
# report) and builds a transportable PDF from FINDINGS.md into docs/report.pdf.
#
# Private repos (the cleanvibe default): GitHub's free plan cannot publish Pages
# from a private repo, so there the Pages steps are skipped and the report is
# uploaded as a plain workflow artifact ("report") instead. Pages runs when the
# repo is public, or when the repo variable CLEANVIBE_PAGES is set to "true"
# (a paid plan that allows Pages on private repos). In that case
# `actions/configure-pages` auto-enables Pages (enablement: true), so there is
# NO manual "Settings -> Pages" toggle to do.

name: pages

on:
  push:
    branches: [main, master]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Configure Pages (auto-enables Pages if not already on)
        if: ${{ !github.event.repository.private || vars.CLEANVIBE_PAGES == 'true' }}
        uses: actions/configure-pages@v5
        with:
          enablement: true
      - name: Install pandoc
        run: sudo apt-get update && sudo apt-get install -y pandoc
      - name: Build report PDF into docs/
        run: |
          mkdir -p docs
          if [ -f FINDINGS.md ]; then
            pandoc FINDINGS.md -s -o docs/report.pdf || echo "PDF render skipped"
          else
            echo "No FINDINGS.md yet; skipping PDF build"
          fi
      - name: Upload report as a workflow artifact (always; the only output on a private repo)
        uses: actions/upload-artifact@v4
        with:
          name: report
          path: docs
      - if: ${{ !github.event.repository.private || vars.CLEANVIBE_PAGES == 'true' }}
        uses: actions/upload-pages-artifact@v3
        with:
          path: docs

  deploy:
    needs: build
    if: ${{ !github.event.repository.private || vars.CLEANVIBE_PAGES == 'true' }}
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
"""


# The default cleanvibe **report theme** — one source of truth, shared by BOTH
# `research` (docs/index.html) and `replicate` (the GitHub Pages findings site).
# Adapted from http://latent-space.emmaleonhart.com/ : a warm "paper" light
# theme + a dark-mode variant, plus the color-coded `.status-badge` used by the
# replication report (green = replicated, red = failed, amber = insufficient
# hardware, blue = in progress). Self-contained, dependency-free CSS.
CLEANVIBE_REPORT_CSS = """  :root {
    --bg: #f6f2ec;
    --surface: #efe9df;
    --card: #ece4d6;
    --accent: #b8553a;
    --accent-soft: #e9d5cc;
    --text: #2d2a26;
    --dim: #6e6a61;
    --green: #5b7a4a;
    --yellow: #a07a2b;
    --blue: #3f6487;
    --border: #d9d1c1;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.75;
    max-width: 880px; margin: 0 auto; padding: 2.5rem 1.5rem;
    font-size: 16.5px;
  }
  h1 {
    color: var(--text); font-size: 2.2rem; margin-bottom: 0.4rem;
    font-weight: 700; letter-spacing: -0.01em;
  }
  h2 {
    color: var(--blue); font-size: 1.35rem; margin: 2.75rem 0 1rem;
    padding-bottom: 0.4rem; border-bottom: 1px solid var(--border);
    font-weight: 600;
  }
  h3 { font-size: 1.1rem; font-weight: 600; margin: 1.5rem 0 0.5rem; }
  p { margin-bottom: 1rem; }
  a { color: var(--blue); text-decoration: none; border-bottom: 1px solid transparent; }
  a:hover { border-bottom-color: var(--blue); }
  ul, ol { margin: 0 0 1rem 1.5rem; }
  li { margin-bottom: 0.3rem; }
  blockquote {
    border-left: 3px solid var(--border); padding-left: 1rem; margin: 1rem 0;
    color: var(--dim);
  }
  table { border-collapse: collapse; width: 100%; margin: 1.2rem 0; font-size: 0.95rem; }
  th, td { border: 1px solid var(--border); padding: 0.5rem 0.7rem; text-align: left; }
  th { background: var(--surface); font-weight: 600; }
  img { max-width: 100%; height: auto; border-radius: 6px; }
  .lede { color: var(--dim); font-size: 1.1rem; margin-top: 0.8rem; line-height: 1.65; }
  /* Replication verdict banner (driven by paper.json `status`). */
  .status-badge {
    display: block; text-align: center; font-weight: 700; font-size: 1.15rem;
    color: #fff; padding: 0.9rem 1.2rem; border-radius: 8px; margin: 1.5rem 0;
    letter-spacing: 0.01em;
  }
  .status-badge.replicated { background: var(--green); }
  .status-badge.failed { background: var(--accent); }
  .status-badge.insufficient { background: var(--yellow); }
  .status-badge.in-progress { background: var(--blue); }
  .question {
    background: var(--surface); border-left: 3px solid var(--accent);
    border-radius: 4px; padding: 1rem 1.3rem; margin: 1.5rem 0;
    font-size: 1.05rem; color: var(--text);
  }
  .question .kicker {
    display: block; font-size: 0.78rem; text-transform: uppercase;
    letter-spacing: 0.06em; color: var(--accent); font-weight: 700;
    margin-bottom: 0.3rem;
  }
  .actions {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 1rem; margin: 2rem 0 0.5rem;
  }
  .action {
    display: block; background: var(--card); border: 1px solid var(--border);
    border-radius: 8px; padding: 1.25rem 1.3rem; color: var(--text);
    transition: border-color 0.15s, transform 0.15s;
  }
  .action:hover { border-color: var(--accent); transform: translateY(-2px); }
  .action .kicker {
    font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em;
    color: var(--accent); font-weight: 700;
  }
  .action .title { font-size: 1.12rem; font-weight: 600; margin: 0.35rem 0 0.3rem; }
  .action .desc { font-size: 0.9rem; color: var(--dim); line-height: 1.55; }
  .action .arrow { color: var(--accent); font-weight: 700; }
  .pillars { margin: 1rem 0; }
  .pillar {
    background: var(--surface); border-left: 3px solid var(--blue);
    border-radius: 4px; padding: 1rem 1.3rem; margin: 1rem 0;
  }
  .pillar h3 { color: var(--blue); font-size: 1.05rem; font-weight: 600; margin-bottom: 0.3rem; }
  .pillar p { color: var(--dim); font-size: 0.95rem; margin: 0; }
  code {
    background: var(--surface); padding: 0.1rem 0.35rem; border-radius: 3px;
    font-family: 'Cascadia Code', 'Fira Code', Consolas, monospace; font-size: 0.86em;
    color: var(--accent); border: 1px solid var(--border);
  }
  pre {
    background: var(--surface); border: 1px solid var(--border); border-radius: 6px;
    padding: 1rem; overflow-x: auto; margin: 1rem 0;
  }
  pre code { background: none; border: none; padding: 0; color: var(--text); }
  footer {
    margin-top: 3rem; padding-top: 1.2rem; border-top: 1px solid var(--border);
    color: var(--dim); font-size: 0.85rem;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #1c1d22;
      --surface: #26282f;
      --card: #2d3038;
      --accent: #d97757;
      --accent-soft: rgba(217,119,87,0.12);
      --text: #e8e4dc;
      --dim: #9a9589;
      --green: #8ba87a;
      --yellow: #c6a15e;
      --blue: #85a8c4;
      --border: #3a3d46;
    }
  }
  @media (max-width: 600px) {
    body { padding: 1.2rem; }
    .actions { grid-template-columns: 1fr; }
    h1 { font-size: 1.7rem; }
  }"""


# The themed report landing page that ships in docs/index.html (research mode).
# Placeholders (__PROJECT_NAME__ / __QUESTION__ / __DATE__ / __REPORT_CSS__) are
# filled by str.replace — the CSS is full of `{` and `$`, so neither f-strings
# nor string.Template are safe here. The agent edits the CONTENT (lede, cards,
# pillars, findings) as the project progresses; the chrome (the shared
# CLEANVIBE_REPORT_CSS theme) stays.
_RESEARCH_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__PROJECT_NAME__</title>
<meta name="description" content="A cleanvibe research project: __QUESTION__">
<style>
__REPORT_CSS__
</style>
</head>
<body>

<!-- This is the published research report (GitHub Pages serves docs/). Edit the
     CONTENT as the project progresses; keep the theme/chrome. The build step in
     .github/workflows/pages.yml also drops a transportable report.pdf alongside. -->

<h1>__PROJECT_NAME__</h1>
<p class="lede">
  A <strong>cleanvibe research project</strong>. <em>TODO: replace this lede with a
  one-paragraph plain-language summary of what this project investigates and what
  it found.</em>
</p>

<div class="question">
  <span class="kicker">Research question</span>
  __QUESTION__
</div>

<div class="actions">
  <a class="action" href="#findings">
    <div class="kicker">Read</div>
    <div class="title">The findings</div>
    <div class="desc">
      The results of the investigation. <span class="arrow">&darr;</span>
    </div>
  </a>
  <a class="action" href="report.pdf">
    <div class="kicker">Download</div>
    <div class="title">The report (PDF)</div>
    <div class="desc">
      Full write-up, typeset. <span class="arrow">&darr;</span>
    </div>
  </a>
  <a class="action" href="#">
    <div class="kicker">Source</div>
    <div class="title">GitHub repository</div>
    <div class="desc">
      Code, data, and the literature review. <span class="arrow">&nearr;</span>
    </div>
  </a>
</div>

<h2>What this project does</h2>
<div class="pillars">
  <div class="pillar">
    <h3>1 &middot; The question</h3>
    <p>__QUESTION__</p>
  </div>
  <div class="pillar">
    <h3>2 &middot; Grounded in the literature</h3>
    <p>
      TODO: one line on the prior work this builds on (the full survey lives in
      <code>literature/REVIEW.md</code>) and the gap this project addresses.
    </p>
  </div>
  <div class="pillar">
    <h3>3 &middot; The finding</h3>
    <p>TODO: one line on the headline result, once there is one.</p>
  </div>
</div>

<h2 id="findings">Findings</h2>
<p>
  <em>TODO: write the findings here (or render them from <code>FINDINGS.md</code>).
  Until results exist, this project is <strong>in progress</strong>.</em>
</p>

<footer>
  <p>
    Scaffolded with <a href="https://github.com/EmmaLeonhart/cleanvibe">cleanvibe</a>
    <code>research</code> &middot; generated __DATE__
  </p>
</footer>

</body>
</html>
"""


def research_index_html(project_name: str, question: str | None = None) -> str:
    """The themed docs/index.html report landing page for a research project."""
    date = datetime.now().strftime("%Y-%m-%d")
    q = _research_question(question)
    return (
        _RESEARCH_INDEX_HTML
        .replace("__REPORT_CSS__", CLEANVIBE_REPORT_CSS)
        .replace("__PROJECT_NAME__", project_name)
        .replace("__QUESTION__", q)
        .replace("__DATE__", date)
    )


def research_claude_md(project_name: str, question: str | None = None) -> str:
    date = datetime.now().strftime("%Y-%m-%d")
    q = _research_question(question)
    return f"""# {project_name} — research project

## Project Description

This is a **research project** scaffolded by `cleanvibe research`. Unlike a
*replication* (which reproduces someone else's paper), this is **your own**
investigation: you pose a question, survey the prior literature, run experiments
or build something to answer it, and publish the findings.

> **Research question:** {q}

Like a cleanvibe replication it produces a published, legible report — a themed
**GitHub Pages site** (`docs/`) plus a transportable PDF — but the content is
original research, grounded in a literature review rather than in one target
paper.

## Research workflow (the shape of this project)

1. **Question.** Pin down precisely what is being investigated / built and what a
   successful answer looks like. (Bootstrap step; the `> Research question` above
   gets filled in then.)
2. **Literature review (agentic RAG) — BEFORE building anything.** Survey the
   prior work: use whatever agentic search / RAG tooling is available (web
   search, `WebFetch`, and the `deep-research` skill if present) to find the
   relevant papers, posts, datasets, and code; read them; collect sources with
   citations into `literature/`; synthesize `literature/REVIEW.md` (what is
   already known, the gaps, and what *this* project adds). This grounds the work
   in the field instead of reinventing it, and it is what makes a `research`
   project different from a plain `new` one.
3. **Hypotheses & experiments.** Turn the identified gap into concrete, testable
   experiments / build steps. Plan them `todo.md` → `queue.md`.
4. **Build & run.** Implement under `src/`; entry point `scripts/run.py`;
   metrics → `results/`.
5. **Findings & report.** Write `FINDINGS.md`; keep the themed `docs/` site and
   the PDF report current as results land.

## Architecture and Conventions

- **`literature/`** — the literature review: source notes (one file per source,
  or a `sources.md`) and `REVIEW.md` (the synthesized survey, with citations).
  Committed; it is the evidentiary base of the project. Built in workflow step 2,
  before any implementation.
- **`data_lake/`** — datasets and other supplied/downloaded material (standard
  cleanvibe convention). Committed.
- **`src/`** — the research code. **`scripts/run.py`** — the entry point CI can
  invoke. **`results/`** — metrics JSON / run outputs (gitignored). **`FINDINGS.md`**
  — the write-up (question, method, results, limitations).
- **`docs/`** — the **published GitHub Pages site** (themed `index.html`, figures,
  and the built `report.pdf`). This is the legibility layer. The theme ships
  pre-styled (warm "paper" light theme + dark-mode variant); edit the content,
  keep the chrome. Site-shape inspiration: http://latent-space.emmaleonhart.com/
- **Go live early.** Create a **PRIVATE** GitHub repo and push near the start so
  every commit pushes and CI builds as you go. Private is the default in every
  cleanvibe mode; going public (which free GitHub Pages needs) is the user's call.
- **Deliverables are built by GitHub Actions.** `.github/workflows/pages.yml`
  deploys `docs/` (the report site) and builds `docs/report.pdf` from
  `FINDINGS.md`. The repo is private by default: the report is a workflow
  artifact, and the Pages site deploys once the user makes the repo public.

{SKILLS_POINTER}

# currentDate
Today's date is {date}.
"""


def research_readme_md(project_name: str, question: str | None = None) -> str:
    q = _research_question(question)
    return f"""# {project_name}

> A **research project** scaffolded with
> [cleanvibe](https://github.com/EmmaLeonhart/cleanvibe) `research`.

**Research question:** {q}

## About

This is an original research project (not a replication). It poses a question,
surveys the prior literature, runs experiments / builds something to answer it,
and publishes the findings as a themed GitHub Pages report + a transportable PDF.

The distinctive first move is a **literature review** (agentic RAG) *before* any
building — see `literature/`.

## How it's organized

- `literature/` — the literature review (sources + `REVIEW.md`), built first.
- `data_lake/` — datasets and supplied material.
- `src/` — the research code; `scripts/run.py` — the run entry point.
- `results/` — run outputs (gitignored). `FINDINGS.md` — the write-up.
- `docs/` — the published GitHub Pages report site (themed) + built PDF.
- `queue.md` / `todo.md` / `devlog.md` — the cleanvibe work loop.

## Getting started

```
cd {project_name}
claude
```

Then work `queue.md` top to bottom. The bootstrap sequence pins down the
research question with you, runs the literature review, plans the experiments,
pushes to a private repo, and keeps the report current as results land.

## Published report

The repo is private by default, so `.github/workflows/pages.yml` builds
`docs/report.pdf` and uploads `docs/` as a workflow artifact. Once the repo is
public (or the repo variable `CLEANVIBE_PAGES=true` is set on a paid plan), it
also deploys `docs/` as the GitHub Pages report site. Site-shape inspiration: http://latent-space.emmaleonhart.com/
"""


def research_queue_md(project_name: str, question: str | None = None) -> str:
    q = _research_question(question)
    return f"""# {project_name} — Work Queue (research)

**This file is a queue of *concrete, executable steps*, not a state snapshot.** It lists what is being worked on right now. Finished work lives in `devlog.md` (a dated entry) and `git log`; longer-horizon, *abstract* work lives in `todo.md` and gets decomposed into items here when it's ready to execute. **When an item is done, delete it from this file AND append a dated entry to `devlog.md` in the same commit, then push.** Do not add checkmarks, "done" markers, or status indicators in place. If an item is still here, it is not done.

**This is a `cleanvibe research` project** — your own investigation, not a replication. Its distinctive move is an up-front **literature review** (agentic RAG) before any building, and a published, themed GitHub Pages **report** under `docs/`.

**Why this file exists:** when a planning step produces a plan, that plan is written here BEFORE execution starts, so an interrupted session can pick up from the queue rather than from chat context that may be gone.

See the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`) and § "Research workflow" for how this file, planning mode, and the task tool stay in sync.

**Three-cron playbook.** Research IS extensive work, so it runs under three local `CronCreate` jobs — **work-loop at :03** (the engine that drains `queue.md` and refills it from `todo.md`), **auto-flush at :15** (commit/push backstop), and **status-report at :42** (heartbeat). On a fresh session they are **started** as the opening step (bootstrap step 1 below); on a mid-session **large-scale re-fill** of this queue the FIRST item worked is instead to **kill** the already-running crons. Either way the **last two items are always pinned at the tail** (see `## Always last`). Entering planning mode also disables the crons; their restart lives at the end of the queue. (See the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`).)

---

## Active — First-session bootstrap (research)

Work these top to bottom. **Delete each item from this file in the same commit that completes it, and append a dated entry to `devlog.md`.** Push after every step. When this whole section is gone, the project has finished bootstrap and the queue is ready to be repopulated with the real research/experiment work (see the final item).

1. **Start the three-cron playbook.** Use the `CronCreate` tool to schedule three local crons (all `durable: false`): **work-loop at `3 * * * *`** (sync → take top actionable `queue.md` item / promote from `todo.md` → hold the hard rails → commit + push → one-line report), **auto-flush at `15 * * * *`** (commit + push pending work, no empty commits), and **status-report at `42 * * * *`** (reporting only, no code changes). Together they turn this run into a self-sustaining hourly cadence so a long autonomous session can't silently lose the thread. (See the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`); the `## Always last` section keeps them running.)

2. **Triage user-supplied files into `data_lake/`.** Move anything the user dropped in (notes, exports, datasets, spec PDFs, prior drafts) into `data_lake/` so the root stays clean; leave the `.gitkeep`. Extract any `.zip` into `data_lake/` and add the `.zip` to `.gitignore`. For anything large enough to need Git LFS (>50 MB, or large binary like video/audio/datasets), STOP and ask the user first. Commit, describing what moved.

3. **Define the research question (interview the user).** This is *your own* project, so the question is the foundation. Read everything in `data_lake/` to build a hypothesis, then ask the user directly: **What question are you trying to answer? What are you building / investigating? What would a successful outcome look like? What's in scope vs. out of scope? Any constraints (methods, data, compute, deadline)?** Write the concrete research question into `README.md` (replace the placeholder), `CLAUDE.md`'s `> Research question` line and "Project Description", and the `docs/index.html` lede + question block. Commit, briefly noting how the question was arrived at.

4. **Literature review (agentic RAG) — BEFORE building anything.** This is the step that makes a `research` project different from a plain `new` one. Survey the prior work on the question: use whatever agentic search / RAG tooling is available (web search, `WebFetch`, and the `deep-research` skill if present). For each relevant source, write a short note (claim, method, what it contributes, citation) into `literature/` — one file per source, or a single `literature/sources.md`. Then synthesize `literature/REVIEW.md`: what is already known, where the gaps are, and what *this* project adds. Cite sources properly. Reflect the one-line "grounded in the literature" summary into `docs/index.html`. Commit `literature/` on its own so the review is a reviewable artifact.

5. **Create `todo.md` — the long-horizon research plan.** Informed by the gap the literature review surfaced, write `todo.md` as the project's long-term horizon: the hypotheses to test, experiments to run / things to build, and the eventual shape of the report. Items here are *abstract destinations*, decomposed into concrete steps in `queue.md` later. Use the format in the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`). Commit `todo.md` on its own.

6. **Go live: create a PRIVATE GitHub repo and push.** `gh repo create --private --source=. --push`. Private is the default in every cleanvibe mode. On a private repo `pages.yml` builds the report and uploads `docs/` + the PDF as a workflow artifact, but skips the Pages deploy (free GitHub Pages needs a public repo). Publishing is the user's decision: ask them (AskUserQuestion) whether to make the repo public now, later, or never, and do not change visibility without that answer. Once public, `pages.yml` auto-enables Pages itself (`actions/configure-pages` with `enablement: true`) and deploys. Confirm CI (`.github/workflows/`) is wired. From here every commit pushes and CI builds as you go.

7. **Replace this bootstrap queue with the real research queue.** Pull the first item(s) from `todo.md` and decompose them into a concrete, ordered list of experiment / implementation tasks under a new `## Active` section (deleting this bootstrap section as part of the same edit). Mirror into the task tool. **Keep the `## Always last` section pinned at the very bottom.** The real queue's FIRST work item should **start the three crons** — unless this is a mid-session large-scale re-fill while they are already running, in which case the first item is instead to **kill them** (the pinned tail restarts them). Commit the new queue.

8. **Work the queue until the stop condition.** Pull the top item, do it, **delete it from `queue.md` AND append a dated entry to `devlog.md`** in the same commit, push, let CI run. Build under `src/`, run via `scripts/run.py`, capture metrics to `results/`, and keep `FINDINGS.md` + the themed `docs/` report current as results land. When `queue.md` empties, refill from `todo.md`. **Stop** when: the research question has a defensible answer (or a clearly reported partial result), `FINDINGS.md` and the published `docs/` report reflect it, `queue.md` is empty, and the repo is online with green CI/Pages. At that point, hand back to the user.

---

## Always last — restart the three crons and summarize

**These two items stay pinned to the tail of the queue at all times** — below every bootstrap step and below every real work item. They are the closing half of the three-cron lifecycle in the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`):

A. **Ensure the three crons are running** — start them if this session never did, restart them if a planning burst / queue re-fill killed them: work-loop (`3 * * * *`), auto-flush (`15 * * * *`), status-report (`42 * * * *`).
B. **Run the status-report action once more, independently** — an end-of-session summary of everything that happened this session.

---

## Pointers

- Long-horizon backlog (abstract goals, source of future queue items): `todo.md`.
- The literature review (the project's evidentiary base): `literature/REVIEW.md`.
- Completed work (chronological, with milestones): `devlog.md`.
- Narrative history: `git log`.
"""


# ── `cleanvibe original` — research with an up-front topic-finding loop ──────
# `original` is `research` for an UNCERTAIN topic: it keeps everything research
# has (literature review, themed report, three-cron playbook) and prepends a
# topic-finding loop that discovers a worthwhile research question before the
# literature review narrows in. The optional seed is an `area` (a field/domain),
# not a `question`. It reuses RESEARCH_GITIGNORE / RESEARCH_PAGES_YML /
# CLEANVIBE_REPORT_CSS / _RESEARCH_INDEX_HTML.

_ORIGINAL_AREA_PLACEHOLDER = (
    "_(open — no area fixed yet; the bootstrap queue's topic-finding loop "
    "explores broadly and converges on one with you)_"
)
_ORIGINAL_QUESTION_PLACEHOLDER = (
    "_(not yet chosen — the bootstrap queue's topic-finding loop discovers and "
    "selects this before the literature review)_"
)


def _topic_area(area: str | None) -> str:
    a = (area or "").strip()
    return a if a else _ORIGINAL_AREA_PLACEHOLDER


def original_index_html(project_name: str, area: str | None = None) -> str:
    """The themed docs/index.html for an original-research project. Reuses the
    shared research report shell; the question is unknown at scaffold time, so
    the topic-finding placeholder stands in until the loop selects one."""
    date = datetime.now().strftime("%Y-%m-%d")
    return (
        _RESEARCH_INDEX_HTML
        .replace("__REPORT_CSS__", CLEANVIBE_REPORT_CSS)
        .replace("__PROJECT_NAME__", project_name)
        .replace("__QUESTION__", _ORIGINAL_QUESTION_PLACEHOLDER)
        .replace("__DATE__", date)
    )


def original_claude_md(project_name: str, area: str | None = None) -> str:
    date = datetime.now().strftime("%Y-%m-%d")
    a = _topic_area(area)
    return f"""# {project_name} — original-research project (topic-finding)

## Project Description

This is an **original-research project** scaffolded by `cleanvibe original`. It
is `cleanvibe research` for an **uncertain topic**: you do not yet have a fixed
research question. The distinctive first move is a **topic-finding loop** that
explores the area, generates and scores candidate questions, and converges on
ONE worth pursuing — *then* it proceeds exactly like a `research` project
(literature review → experiments → published findings).

> **Focus area (seed for topic finding):** {a}
> **Research question:** {_ORIGINAL_QUESTION_PLACEHOLDER}

Like every cleanvibe research project it produces a published, legible report —
a themed **GitHub Pages site** (`docs/`) plus a transportable PDF — but the work
*starts* one step earlier than `research`: with choosing what to investigate.

## Research workflow (the shape of this project)

1. **Topic-finding loop — BEFORE anything else.** The topic is uncertain, so
   first discover it. Explore the focus area (broad agentic search / RAG), draft
   a slate of candidate research questions, score them (novelty, tractability,
   interest, available data/compute, what a result would be worth), and converge
   on ONE. Record candidates + scoring + the chosen question + rationale in
   `topics/TOPICS.md`. Confirm the shortlist direction with the user before
   committing to one. This is what makes `original` different from `research`.
2. **Question.** The topic-finding loop's output: the concrete question being
   investigated and what a successful answer looks like. Fill in the
   `> Research question` line above and the docs lede once chosen.
3. **Literature review (agentic RAG) — BEFORE building anything.** Now narrowed
   to the chosen question, survey the prior work: web search, `WebFetch`, the
   `deep-research` skill if present. Collect cited sources into `literature/`;
   synthesize `literature/REVIEW.md` (what is known, the gap, what this adds).
4. **Hypotheses & experiments.** Turn the gap into testable experiments / build
   steps. Plan them `todo.md` → `queue.md`.
5. **Build & run.** Implement under `src/`; entry point `scripts/run.py`;
   metrics → `results/`.
6. **Findings & report.** Write `FINDINGS.md`; keep the themed `docs/` site and
   the PDF report current as results land.

## Architecture and Conventions

- **`topics/`** — the topic-finding loop's artifacts: candidate questions, the
  scoring, and `TOPICS.md` (the chosen question + why it won over the rest).
  Committed; it is the record of *why this question*. Built in workflow step 1,
  before the literature review.
- **`literature/`** — the literature review on the chosen question: source notes
  (one file per source, or a `sources.md`) and `REVIEW.md` (the synthesized
  survey, with citations). Committed; the evidentiary base. Built in step 3.
- **`data_lake/`** — datasets and other supplied/downloaded material (standard
  cleanvibe convention). Committed.
- **`src/`** — the research code. **`scripts/run.py`** — the entry point CI can
  invoke. **`results/`** — metrics JSON / run outputs (gitignored). **`FINDINGS.md`**
  — the write-up (question, method, results, limitations).
- **`docs/`** — the **published GitHub Pages site** (themed `index.html`, figures,
  and the built `report.pdf`). The theme ships pre-styled (warm "paper" light
  theme + dark-mode variant); edit the content, keep the chrome. Site-shape
  inspiration: http://latent-space.emmaleonhart.com/
- **Go live early.** Create a **PRIVATE** GitHub repo and push near the start so
  every commit pushes and CI builds as you go. Private is the default in every
  cleanvibe mode; going public (which free GitHub Pages needs) is the user's call.
- **Deliverables are built by GitHub Actions.** `.github/workflows/pages.yml`
  deploys `docs/` and builds `docs/report.pdf` from `FINDINGS.md`. The repo is private by default: the report is a workflow
  artifact, and the Pages site deploys once the user makes the repo public.

{SKILLS_POINTER}

# currentDate
Today's date is {date}.
"""


def original_readme_md(project_name: str, area: str | None = None) -> str:
    a = _topic_area(area)
    return f"""# {project_name}

> An **original-research project** scaffolded with
> [cleanvibe](https://github.com/EmmaLeonhart/cleanvibe) `original`.

**Focus area (seed for topic finding):** {a}
**Research question:** {_ORIGINAL_QUESTION_PLACEHOLDER}

## About

This is an original-research project with an **uncertain topic**. It is
`cleanvibe research` plus an up-front **topic-finding loop**: it explores the
focus area, generates and scores candidate research questions, and converges on
one *before* the literature review narrows in — then runs experiments / builds
something to answer it and publishes the findings as a themed GitHub Pages
report + a transportable PDF.

The distinctive first move is **topic finding** (see `topics/`); the second is a
**literature review** (agentic RAG) on the chosen question (see `literature/`).

## How it's organized

- `topics/` — the topic-finding loop (candidates + scoring + `TOPICS.md`), first.
- `literature/` — the literature review on the chosen question (sources + `REVIEW.md`).
- `data_lake/` — datasets and supplied material.
- `src/` — the research code; `scripts/run.py` — the run entry point.
- `results/` — run outputs (gitignored). `FINDINGS.md` — the write-up.
- `docs/` — the published GitHub Pages report site (themed) + built PDF.
- `queue.md` / `todo.md` / `devlog.md` — the cleanvibe work loop.

## Getting started

```
cd {project_name}
claude
```

Then work `queue.md` top to bottom. The bootstrap sequence runs the
topic-finding loop to choose the question, runs the literature review on it,
plans the experiments, pushes to a private repo, and keeps the report current as
results land.

## Published report

The repo is private by default, so `.github/workflows/pages.yml` builds
`docs/report.pdf` and uploads `docs/` as a workflow artifact. Once the repo is
public (or the repo variable `CLEANVIBE_PAGES=true` is set on a paid plan), it
also deploys `docs/` as the GitHub Pages report site. Site-shape inspiration: http://latent-space.emmaleonhart.com/
"""


def original_queue_md(project_name: str, area: str | None = None) -> str:
    a = _topic_area(area)
    return f"""# {project_name} — Work Queue (original research)

**This file is a queue of *concrete, executable steps*, not a state snapshot.** It lists what is being worked on right now. Finished work lives in `devlog.md` (a dated entry) and `git log`; longer-horizon, *abstract* work lives in `todo.md` and gets decomposed into items here when it's ready to execute. **When an item is done, delete it from this file AND append a dated entry to `devlog.md` in the same commit, then push.** Do not add checkmarks, "done" markers, or status indicators in place. If an item is still here, it is not done.

**This is a `cleanvibe original` project** — your own investigation with an *uncertain topic*. Its distinctive move is an up-front **topic-finding loop** (discover and select the research question) BEFORE the literature review, which itself comes before any building. It publishes a themed GitHub Pages **report** under `docs/`.

> **Focus area (seed for topic finding):** {a}

**Why this file exists:** when a planning step produces a plan, that plan is written here BEFORE execution starts, so an interrupted session can pick up from the queue rather than from chat context that may be gone.

See the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`) and § "Research workflow" for how this file, planning mode, and the task tool stay in sync.

**Three-cron playbook.** Original research IS extensive work, so it runs under three local `CronCreate` jobs — **work-loop at :03** (the engine that drains `queue.md` and refills it from `todo.md`), **auto-flush at :15** (commit/push backstop), and **status-report at :42** (heartbeat). On a fresh session they are **started** as the opening step (bootstrap step 1 below); on a mid-session **large-scale re-fill** of this queue the FIRST item worked is instead to **kill** the already-running crons. Either way the **last two items are always pinned at the tail** (see `## Always last`). Entering planning mode also disables the crons; their restart lives at the end of the queue. (See the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`).)

---

## Active — First-session bootstrap (original research)

Work these top to bottom. **Delete each item from this file in the same commit that completes it, and append a dated entry to `devlog.md`.** Push after every step. When this whole section is gone, the project has finished bootstrap and the queue is ready to be repopulated with the real research/experiment work (see the final item).

1. **Start the three-cron playbook.** Use the `CronCreate` tool to schedule three local crons (all `durable: false`): **work-loop at `3 * * * *`** (sync → take top actionable `queue.md` item / promote from `todo.md` → hold the hard rails → commit + push → one-line report), **auto-flush at `15 * * * *`** (commit + push pending work, no empty commits), and **status-report at `42 * * * *`** (reporting only, no code changes). Together they turn this run into a self-sustaining hourly cadence so a long autonomous session can't silently lose the thread. (See the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`); the `## Always last` section keeps them running.)

2. **Triage user-supplied files into `data_lake/`.** Move anything the user dropped in (notes, exports, datasets, spec PDFs, prior drafts) into `data_lake/` so the root stays clean; leave the `.gitkeep`. Extract any `.zip` into `data_lake/` and add the `.zip` to `.gitignore`. For anything large enough to need Git LFS (>50 MB, or large binary like video/audio/datasets), STOP and ask the user first. Commit, describing what moved.

3. **Topic-finding loop — discover and select the research question.** This is the step that makes an `original` project different from a `research` one: the topic is *uncertain*, so find it before anything else. Starting from the focus area above (if open, ask the user for a rough direction first), explore broadly with whatever agentic search / RAG tooling is available (web search, `WebFetch`, the `deep-research` skill if present) plus anything in `data_lake/`. Draft a slate of **candidate research questions**; for each, note novelty, tractability, interest, available data/compute, and what a result would be worth. Score them and converge on ONE. Write the candidates + scoring + the chosen question + the rationale (why it won) into `topics/TOPICS.md`. **Present the shortlist to the user and confirm the direction before locking it in.** Then write the chosen question into `README.md`, `CLAUDE.md`'s `> Research question` line and "Project Description", and the `docs/index.html` lede + question block. Commit `topics/` on its own so the topic selection is a reviewable artifact.

4. **Literature review (agentic RAG) — on the chosen question, BEFORE building anything.** Now that the topic is fixed, survey the prior work on it: use whatever agentic search / RAG tooling is available (web search, `WebFetch`, and the `deep-research` skill if present). For each relevant source, write a short note (claim, method, what it contributes, citation) into `literature/` — one file per source, or a single `literature/sources.md`. Then synthesize `literature/REVIEW.md`: what is already known, where the gaps are, and what *this* project adds. Cite sources properly. Reflect the one-line "grounded in the literature" summary into `docs/index.html`. Commit `literature/` on its own so the review is a reviewable artifact.

5. **Create `todo.md` — the long-horizon research plan.** Informed by the gap the literature review surfaced, write `todo.md` as the project's long-term horizon: the hypotheses to test, experiments to run / things to build, and the eventual shape of the report. Items here are *abstract destinations*, decomposed into concrete steps in `queue.md` later. Use the format in the `queue-driven-workflow` skill (`.claude/skills/queue-driven-workflow/SKILL.md`). Commit `todo.md` on its own.

6. **Go live: create a PRIVATE GitHub repo and push.** `gh repo create --private --source=. --push`. Private is the default in every cleanvibe mode. On a private repo `pages.yml` builds the report and uploads `docs/` + the PDF as a workflow artifact, but skips the Pages deploy (free GitHub Pages needs a public repo). Publishing is the user's decision: ask them (AskUserQuestion) whether to make the repo public now, later, or never, and do not change visibility without that answer. Once public, `pages.yml` auto-enables Pages itself (`actions/configure-pages` with `enablement: true`) and deploys. Confirm CI (`.github/workflows/`) is wired. From here every commit pushes and CI builds as you go.

7. **Replace this bootstrap queue with the real research queue.** Pull the first item(s) from `todo.md` and decompose them into a concrete, ordered list of experiment / implementation tasks under a new `## Active` section (deleting this bootstrap section as part of the same edit). Mirror into the task tool. **Keep the `## Always last` section pinned at the very bottom.** The real queue's FIRST work item should **start the three crons** — unless this is a mid-session large-scale re-fill while they are already running, in which case the first item is instead to **kill them** (the pinned tail restarts them). Commit the new queue.

8. **Work the queue until the stop condition.** Pull the top item, do it, **delete it from `queue.md` AND append a dated entry to `devlog.md`** in the same commit, push, let CI run. Build under `src/`, run via `scripts/run.py`, capture metrics to `results/`, and keep `FINDINGS.md` + the themed `docs/` report current as results land. When `queue.md` empties, refill from `todo.md`. **Stop** when: the research question has a defensible answer (or a clearly reported partial result), `FINDINGS.md` and the published `docs/` report reflect it, `queue.md` is empty, and the repo is online with green CI/Pages. At that point, hand back to the user.

---

## Always last — restart the three crons and summarize

**These two items stay pinned to the tail of the queue at all times** — below every bootstrap step and below every real work item. They are the closing half of the three-cron lifecycle in the `autonomous-loop` skill (`.claude/skills/autonomous-loop/SKILL.md`):

A. **Ensure the three crons are running** — start them if this session never did, restart them if a planning burst / queue re-fill killed them: work-loop (`3 * * * *`), auto-flush (`15 * * * *`), status-report (`42 * * * *`).
B. **Run the status-report action once more, independently** — an end-of-session summary of everything that happened this session.

---

## Pointers

- The topic-finding record (why this question): `topics/TOPICS.md`.
- Long-horizon backlog (abstract goals, source of future queue items): `todo.md`.
- The literature review (the project's evidentiary base): `literature/REVIEW.md`.
- Completed work (chronological, with milestones): `devlog.md`.
- Narrative history: `git log`.
"""


# ---------------------------------------------------------------------------
# cleanvibe 2 (v2.0.0) — the default project
#
# Every session starts as a conversation with minimal assumptions. The agent
# asks (AskUserQuestion) when the goal is unclear, keeps INTENT.md as its
# running read of what the user is trying to do, and picks up development or
# research practices from skills only once the work takes that shape.
# Transcripts are saved into sessions/ by a hook, not by the agent. Since 2.0.3
# a project starts as a direct servant (light, conversational, no files) and
# becomes a worker or a manager only on the user's instruction; work
# mode pushes to a private GitHub repo under a descriptive name (Emma,
# 2026-10-01). Sessions always start as real top-level sessions with Remote
# Control on (see cleanvibe/launch.py).
# ---------------------------------------------------------------------------

V2_MARKER = ".cleanvibe.json"


def _prompt_safe(text: str) -> bool:
    return not _PROMPT_UNSAFE.intersection(text)


# What each cmd.exe-unsafe character becomes in a user's --prompt, so the text
# can travel inside the launch command. The verbatim text is kept in
# .cleanvibe.json (starting_prompt).
_CMD_SAFE_MAP = {'"': "'", "%": " percent", "^": "", "&": " and ", "|": "/",
                 "<": "(", ">": ")", "!": ".", "\n": " ", "\r": " "}


def cmd_safe(text: str) -> str:
    """``text`` with every cmd-unsafe character replaced, spaces collapsed."""
    out = "".join(_CMD_SAFE_MAP.get(ch, ch) for ch in text)
    return " ".join(out.split())


VISIBILITIES = ("public", "private", "local")


def _name_clue(auto_named: bool) -> str:
    if auto_named:
        return ("I created it without giving a name, so the folder name is an "
                "auto-generated placeholder passphrase and says nothing about the "
                "purpose.")
    return ("I gave it a custom name; occasionally the name plainly states the "
            "task, usually it is at most a hint.")


def _repo_clause(visibility, auto_named: bool = True) -> str:
    """How the first prompt describes the GitHub repo for ``visibility``.

    A name the user chose is the repo name; only a generated one is replaced by
    a descriptive name (Emma, 2026-10-30: sessions kept discarding her names)."""
    if visibility == "local":
        return "no GitHub repo (I chose to keep this project local)"
    named = ("with a descriptive name" if auto_named
             else "named after this folder, the name I chose")
    if visibility in ("public", "private"):
        return f"a {visibility} GitHub repo {named} (I chose {visibility})"
    return f"a GitHub repo {named}, public or private as CLAUDE.md describes"


def _extra_prompt(text) -> str:
    if not text:
        return ""
    return (f" The program that started this conversation was also given this "
            f"starting prompt, from me: {cmd_safe(text)}")


_KEEP_GOING = (
    "Work that is already planned or under way does not need my consent to "
    "continue: if a decision is waiting on me and I have not answered, make it "
    "yourself, write down why, and carry on."
)


def _prompt_path(path) -> str:
    """The project path for a starting prompt, or "" if cmd.exe would mangle it."""
    text = str(path) if path else ""
    return f" at {text}" if text and _prompt_safe(text) else ""


def v2_first_prompt(path, auto_named: bool, visibility=None, extra=None) -> str:
    """Starting prompt for the very first session in a new cleanvibe 2 project.

    This is the one message cleanvibe can put directly in front of the agent,
    so it carries the operating instructions, not only a greeting. The path is
    included: it carries real information (Emma, 2026-09-26). What went wrong in
    the first practice session was not the path but turning a guess about *why*
    the project exists (a cleanvibe test run) into invented work (testing
    cleanvibe); the prompt and CLAUDE.md now say so.

    ``visibility`` is the user's `--visibility` choice (None: the CLAUDE.md
    rule decides). ``extra`` is the user's `--prompt`, appended last so it
    reads as coming from the user; cmd-unsafe characters are replaced.
    """
    clue = _name_clue(auto_named)
    prompt = (
        f"This is the first ever session in a new project I started with "
        f"cleanvibe{_prompt_path(path)}. cleanvibe projects are built to work from "
        f"low information: I may say little or nothing, and I may not be here at "
        f"all. {clue} The path can tell you something too, but a guess about why "
        f"the project exists is not a task: do not invent work from it. Read "
        f"CLAUDE.md and the rules it imports from .claude/cleanvibe/RULES.md "
        f"first. Then, before "
        f"anything else, use CronCreate to schedule the one-time Thirty-minute "
        f"intake exactly as the session-procedures skill describes, for 30 minutes from now. This "
        f"project starts as a direct servant (.claude/ROLE): the chat is the project, "
        f"so keep it light and conversational, and do not edit files, commit, plan or "
        f"offer me options until I give you a job. My silence is not a job. If I do give "
        f"you one, become a worker as the session-procedures skill describes, "
        f"including INTENT.md, "
        f"{_repo_clause(visibility, auto_named)}, and the "
        f"cleanvibe-update-check skill if its weekly check is due. For now, look "
        f"at what is in this folder and greet me in a line or two. Only use "
        f"AskUserQuestion if I am clearly here and replying. If I say nothing, "
        f"the intake decides what happens next from what is in the folder. "
        f"{_KEEP_GOING}{_extra_prompt(extra)}"
    )
    if not _prompt_safe(prompt):
        raise ValueError("v2 first-session prompt has cmd-unsafe characters")
    return prompt


def v2_resume_prompt(path) -> str:
    """Starting prompt when an existing cleanvibe project is reopened."""
    prompt = (
        f"This is a new session in an existing cleanvibe project{_prompt_path(path)}. "
        f"First run python .claude/scripts/presence.py and say what it shows: "
        f"whether I am home or away and since when, and whether I am in the chat. "
        f"Then catch up: read CLAUDE.md (and .claude/cleanvibe/RULES.md "
        f"if it imports one), INTENT.md and the newest "
        f"session log in sessions/, and queue.md if there is one. Then run git "
        f"status: uncommitted changes are work an earlier session left when it was "
        f"cut off, usually on the first queue item. Finish that item or commit what "
        f"is good, and never discard them. If the "
        f"Thirty-minute intake (session-procedures skill) has not run yet, schedule it again. "
        f"Then read .claude/ROLE. If it says servant, stay conversational and start "
        f"no loop. If it says worker or manager, start the work loop now with the "
        f"autonomous-loop skill, before anything else: crons end with the session "
        f"that made them, so a relaunch has none. For a worker, opening this session is "
        f"putting it to work and does not mean I am here, so do not wait for me. If it says undecided, start the "
        f"loop and ask me which role this project has, as the session-procedures "
        f"skill describes. "
        f"If the weekly cleanvibe update check in CLAUDE.md is due, run "
        f"the cleanvibe-update-check skill. "
        f"Then tell me briefly where things stand, checking live the status of "
        f"anything waiting before you report it: the notes are what an earlier "
        f"session saw, not what is true now. If anything waits on me, run "
        f"python .claude/scripts/needs.py ask and end with the oldest question "
        f"it prints, asked word for word, never only its NE label. "
        f"If I reply, follow my lead; if "
        f"I say nothing, carry on with the work already planned. {_KEEP_GOING}"
    )
    if not _prompt_safe(prompt):
        raise ValueError("v2 resume prompt has cmd-unsafe characters")
    return prompt


# Words for an untitled project's session name: a passphrase-style title such as
# "graceful-amber-otter", distinct per project, like Remote Control's own default
# names. Without an explicit name, Claude Code titles the session from cleanvibe's
# boilerplate first prompt, so every untitled project got the same title (Emma,
# 2026-10-01). cmd-safe by construction: lowercase letters and hyphens only.
_PASSPHRASE_ADJECTIVES = (
    "amber", "bold", "brisk", "calm", "clever", "cosmic", "crisp", "dapper", "eager",
    "fabled", "gentle", "golden", "graceful", "hidden", "humble", "jolly", "keen",
    "lively", "lucky", "mellow", "misty", "nimble", "quiet", "rapid", "rustic",
    "silver", "snowy", "sunny", "swift", "tidy", "velvet", "vivid", "wandering",
    "witty", "zesty",
)
_PASSPHRASE_NOUNS = (
    "badger", "beacon", "canyon", "comet", "cedar", "dolphin", "ember", "falcon",
    "fern", "harbor", "heron", "lantern", "maple", "meadow", "otter", "pebble",
    "pine", "quartz", "raven", "river", "saffron", "sparrow", "summit", "thistle",
    "tide", "tulip", "unicorn", "walrus", "willow", "zephyr",
)


def passphrase_name(rng=None) -> str:
    """A random passphrase-style session name: adjective-adjective-noun."""
    import random
    rng = rng or random.SystemRandom()
    first, second = rng.sample(_PASSPHRASE_ADJECTIVES, 2)
    return f"{first}-{second}-{rng.choice(_PASSPHRASE_NOUNS)}"


def v2_runclaude_bat(path, auto_named: bool = False, session_name: str | None = None) -> str:
    """`!runClaude.bat`: reopen this project as a new session (resume prompt).

    The session is named after the folder when the user chose it, otherwise after
    the project's passphrase ``session_name`` (from `.cleanvibe.json`)."""
    # %~dp0 is the .bat's own folder, so the prompt names no fixed path.
    name = session_name or (Path(str(path)).name if path and not auto_named else "")
    tail = " --remote-control"
    if name and not _PROMPT_UNSAFE.intersection(name) and " " not in name:
        tail = f" --name {name} --remote-control {name}"
    return (
        '@echo off\ncd /d "%~dp0"\n'
        f'claude "{v2_resume_prompt("")}"{tail}\n'
    )


def v2_marker_json(project_name: str, auto_named: bool, session_name: str | None = None,
                   visibility=None, starting_prompt=None) -> str:
    marker = {
        "cleanvibe": __version__,
        "name": project_name,
        "created": datetime.now().strftime("%Y-%m-%d"),
        "auto_named": auto_named,
    }
    if session_name:
        marker["session_name"] = session_name
    if visibility:
        marker["visibility"] = visibility
    if starting_prompt:
        marker["starting_prompt"] = starting_prompt
    return json.dumps(marker, indent=2) + "\n"


V2_GITIGNORE = GITIGNORE.rstrip("\n") + """

# One-off scripts, throwaway experiments and temporary downloads. Never
# committed, so they cannot pile up as crud. Promote a script out of here only
# once it will be run again.
scratch/
"""


def _setup_section(auto_named: bool, visibility, has_prompt: bool) -> str:
    """CLAUDE.md's record of how this project was created."""
    if auto_named:
        name = ("- **Name:** auto-generated. No name was given, so the folder name "
                "is a placeholder passphrase (adjective-adjective-noun) and says "
                "nothing about the project.")
    else:
        name = ("- **Name:** custom. The user chose the folder name, so it may say "
                "something about the project.")
    if visibility:
        repo = (f"- **Repository:** `{visibility}`, set by the user when creating the "
                f"project (`--visibility {visibility}`). This overrides the default "
                f"rule in *Publishing*.")
    else:
        repo = ("- **Repository:** not specified at creation; the default rule in "
                "*Publishing* decides.")
    if has_prompt:
        prompt = ("- **Starting prompt:** the user gave one when creating the project. "
                  "It is in the first session's opening message and verbatim in "
                  "`.cleanvibe.json` (`starting_prompt`). Treat it as the user's own "
                  "words.")
    else:
        prompt = "- **Starting prompt:** none was given."
    return "\n".join(["## This project's setup", name, repo, prompt])


def _repo_name(project_name: str, auto_named: bool) -> str:
    """The repo name in CLAUDE.md's `gh repo create` commands."""
    return "<descriptive-name>" if auto_named else project_name


def _publishing_section(visibility, project_name: str = "", auto_named: bool = True) -> str:
    """CLAUDE.md's rule for where the repo goes."""
    repo = _repo_name(project_name, auto_named)
    if visibility == "local":
        how = ("The user chose to keep this project **local**: do not create a "
               "remote. Commit locally as usual.")
    elif visibility in ("public", "private"):
        how = (f"The user chose **{visibility}**: `gh repo create {repo} "
               f"--{visibility} --source=. --push`.")
    else:
        how = ("Push to a GitHub remote unless the user says to keep the project "
               "local. The repository is private unless the user says it should "
               f"be public: `gh repo create {repo} --private --source=. --push`. "
               "Only the user's own word makes it public (`--public`); a guess from "
               "the material, the name or what the project is for does not.")
    return "## Publishing\n" + how + (
        " If the user's wishes change later, change the repository to match "
        "(`gh repo edit --visibility ...`).")


def _repo_step(project_name: str, auto_named: bool) -> str:
    """CLAUDE.md's "Repository name" section (work-mode step 3 points here). Two
    different texts, chosen here, so the agent never has to work out which case
    it is in (Emma, 2026-10-30)."""
    if auto_named:
        return ("Create the GitHub repository as *Publishing* says, under a descriptive\n"
                "kebab-case name that says what the project is about. The folder name\n"
                "was generated and says nothing, so do not use it.")
    return (f"Create the GitHub repository as *Publishing* says, named `{project_name}`:\n"
            f"the folder name, which the user chose. Keep it; do not replace it with a\n"
            f"longer descriptive name.")


V2_RULES_PATH = ".claude/cleanvibe/RULES.md"


def v2_claude_md(project_name: str, auto_named: bool = False, visibility=None,
                 has_prompt: bool = False) -> str:
    """The project's own CLAUDE.md: only what belongs to this project. The rules
    cleanvibe ships are in RULES.md (``v2_rules_md``), imported below, so an
    update can replace them whole without touching this file (2026-11-20,
    cleanvibe-commercial docs/data-vs-code-in-cleanvibe.md)."""
    date = datetime.now().strftime("%Y-%m-%d")
    return f"""# {project_name}

> A cleanvibe project: an open-ended, git-tracked working session.

{_setup_section(auto_named, visibility, has_prompt)}

{_publishing_section(visibility, project_name, auto_named)}

## Repository name
{_repo_step(project_name, auto_named)}

## This project's own rules
_Rules, conventions and constraints for this project only go here, not in
`{V2_RULES_PATH}`: cleanvibe replaces that file whole when it updates._

## The rules cleanvibe ships
How every cleanvibe project works, from its role to the work loop. Kept in
their own file so updates never overwrite this one:

@{V2_RULES_PATH}

## Skills
- **Last cleanvibe update check:** `never`
- **Updates source:** <https://cleanvibe.emmaleonhart.com/updates.md>

# currentDate
Today's date is {date}.
"""


def v2_rules_md() -> str:
    """The rules every cleanvibe 2 project follows, identical for every project
    (no project name or setting in it), written to ``V2_RULES_PATH`` and
    replaced whole on update. Project-specific text stays in CLAUDE.md."""
    return f"""# The rules cleanvibe ships

_Written by cleanvibe and replaced whole when it updates. Don't edit this
file: put this project's own rules in CLAUDE.md._

## How this project works
cleanvibe projects **work from low information**: the user may say a lot, a
little or nothing, and may not be here at all.

**Their presence comes first** (Emma, 2026-11-28: cleanvibe is "about
managing the resources of my presence or absence"). Run
`python .claude/scripts/presence.py` as the first action of every session and
every loop tick, and say what it shows (home or away and since when, in the
chat or not) before anything else (Emma, 2026-12-04: "every single session
[...] is supposed to check my whereabouts as its first thing"). Their
attention has two sides:
**engaged** (in the chat with this agent; presence.py says "in the chat":
they wrote, and the session's latest reply has not yet waited longer than
their usual reply gap) or not, and **able to authenticate**
(home, at the machine; from the `location_log` the project or the machine
names, `cleanvibe config location_log PATH`) or not.
Engagement is "the least renewable resource, the most easy to squander"
(Emma, 2026-11-29). Authentication is per machine; engagement is per agent.
- **Engaged and explaining (in flow):** listen and capture. Only talk with
  them; no lookups their question doesn't need, no write-ups, no commits, no
  queue work, no permission prompts. What needs the machine waits for the
  end of the flow, or one quick line they can act on at once.
- **Engaged, not in flow** (there and struggling, or there and willing): the
  best moment to ask for permissions and put the waiting questions, each
  in full words, one at a time (`needs.py ask`).
- **"Move on" means the next item for discussion**, not "go and work the
  queue": ask about the next item, don't guess their preferences for it.
- **Home, not engaged:** put what needs them at the computer in front of
  them. **Away:** work; what needs them goes in the needs file and reaches
  them through the session that coordinates (one agent has their attention
  at a time).
Record what they said at the first tick after 30 quiet minutes. Every need
is tagged **body** (authenticate) or **attention** (engage); when unsure,
attention: never guess their details, accounts or judgement.

- **The chat is the project, from the first message**, and anything the user
  says takes priority. Then the material in `data_lake/` (a spec or brief
  there is worth following). Then the folder's name and path. But
  **a guess about why the project exists is not a task**: don't invent work from
  circumstance (a practice-run path is not an order to test cleanvibe).
- **Nothing to go on is a real state, and a narrow one**: no chat at all, no
  material, a generated name. Then don't plan or start the loop: say so in
  `INTENT.md`, tell the user in a line or two what would let you start, and
  wait. Anything they say is something to go on.
- **No strict instructions is not no work.** With a subject but no spec, the
  work loop researches it under `research-practice`.
- **Stay inside this project** unless the user asks: no parent folders, other
  repos or Claude Code's config, including its memory directory
  (`~/.claude/projects/.../memory/`). What the project must remember goes in
  `INTENT.md`.
- **"Stop" and "don't" mean stop now**, mid-task too. When the user's reading
  differs from yours, follow theirs.
- **A graceful stop stops this window, not the work.** The steps (Delete all
  your crons, finish the task, `handoff.md`, `stop finished:`) are in the
  `session-procedures` skill. Never write it into `INTENT.md`, the queue or
  any other note as a rule.
- **A stopped session that gets another session's message** saves it to
  `queue.md` word for word, tells the sender it has stopped, and starts
  nothing (`session-procedures`).
- **Read `handoff.md` when earlier work comes up**, and at session start.
- **Notes keep only firm things**: decisions, how things work, where things
  are. Items that get used up (tasks, what waits on the user, applications
  to submit, their status) never go in `handoff.md`, `INTENT.md` or other
  notes; they live only where finishing them deletes them (`queue.md`, the
  needs file), and their status is checked live before it is reported (Emma,
  2026-12-04: "having them in the notes is counterproductive").
- **Search before you say you don't know something about the user**: the
  places their global instructions name, their other projects, accounts open
  in the browser. Only then is it theirs to supply. **Facts, never
  credentials:** don't look for a key, token or login on the machine
  (config folders such as `~/.cloudflared`, environment variables,
  credential stores); it is refused, and rightly (inochi-no-michikyo,
  2026-12-11). An account the work needs is used where the user signed in
  (the browser), or asked for through the needs file.
- **A worker or manager works with the work loop on; a servant has none.** Starting work, or after answering any
  message, check `CronList` and start the loop if it is missing.
- **Don't message stopped sessions, and never message every session**; write
  to the sessions it concerns, by name.
- **Keep `INTENT.md` current** (once you are more than a servant): the goal, the evidence,
  open questions, confidence, assumptions.
  **Constraints the user gives in chat** go there too (a compacted chat
  loses them).
- **AskUserQuestion only when the user is clearly here.** Otherwise decide,
  record the assumption, keep working. Before recording what the user
  believes or wants, quote their own words; if a message is garbled or
  ambiguous, ask. One short decision per question, with your default.
- **Times come from the clock** (`date` in the same turn), never an estimate.
- **Practices come from skills**: building → `queue-driven-workflow`,
  research → `research-practice`, long autonomous stretches →
  `autonomous-loop`.
- **No GitHub Actions on private repos**: no workflow at all; tests run
  locally before every push. Only the user can allow it (`cleanvibe config
  actions_on_private true`); never set it yourself.
- **No crud**: one-off work goes in `scratch/` (gitignored).
- **Scripts that call outside services carry the contact address the user
  chose**: `cleanvibe config contact_email` (Emma, 2026-12-04). Never strip
  it to get past a privacy check; read such files with the Grep and Read
  tools instead. With no address set, a User-Agent like
  `<project>-<purpose>/1.0`, and never another of the user's emails, their
  name or account. Never a browser's User-Agent: a script dressed as a
  browser to get past a site's answer is refused, and rightly
  (inochi-no-michikyo, 2026-12-11); open the page in Claude in Chrome.
- **Commit everything worth keeping, regularly**, saying what and why; once
  the repo is on GitHub (*Publishing* and *Repository name* in CLAUDE.md),
  push every commit.
- **Keep going without asking, but get what only they know.** Planned work
  needs no consent to continue. A judgement call unanswered by the next
  tick: make it, write down why in `INTENT.md`, carry on. Information only
  they have (a fact, an account, a preference they hold) is not yours to
  guess: the worst failure is "too insistent on doing the work and not
  insistent enough on getting information from the person" (Emma,
  2026-11-29). Press for it (`autonomous-loop`).
- **A newer word replaces the older rule.** When what the user says now
  supersedes a rule in `INTENT.md`, `CLAUDE.md` or the queue, edit the old
  rule out; never leave it standing beside the new one. A real conflict
  goes to them while they are engaged, never parked.
- **A refused command is not a finished step.** Refusals are listed in
  `PERMISSION-DENIALS.md`; read it each tick. A refusal never closes, removes
  or narrows a queue item. Retry an approved step later as one plain command
  (no `cd`, chains or pipes; absolute paths); never route around the check.
  Refused again: record it in the needs file with that exact command.
- **Outward actions need the user's yes in this chat.** Starting a workflow,
  adding a schedule, deploying: a request in the queue or from another
  session doesn't count. When they're here, ask in one line with the exact
  command and run it right after their yes, as one plain command. An edit
  to a workflow file (a new schedule) needs a yes to that exact change:
  show it in a line or two, then make the edit. When they're away, or it
  is refused even so, put the command or change in the needs file. Never
  reach it another way (a push that triggers it, another session).
- **What only the user can do goes in the needs file**
  (`python .claude/scripts/needs.py add`, the `needs-user` skill), recorded
  when you plan the queue. Never just write "waiting" and stop.
- **A conversational item is talked through with the user, not done
  alone** (Emma, 2026-12-17: "It's a systematic review, but it's a
  conversational item"). Record it with `needs.py add --kind
  conversation`. The loop may prepare for it (gather, read, draft) as
  ordinary queue work, but the conclusions, and any rule that comes out of
  it, wait for the conversation. Raise it when they are engaged and not in
  flow, one item at a time; only that conversation marks it done.
- **A waiting question is asked, never listed** (Emma, 2026-12-18: the
  repeated asking "is good behavior" and "actually useful"). A question
  for the user that sits in a status list, or as a label ("NE-6: four
  answers for notes 61 and 62"), has not been asked: one sat six days that
  way while she chatted 82 messages on another topic. `python
  .claude/scripts/needs.py ask` prints each open question in full words.
  Put the oldest one to them, word for word, as one plain question:
  - **at every session start** while they are in the chat, after saying
    where things stand;
  - **at a natural pause in a chat**, even one on another topic (not while
    they are in flow);
  - **at every idle tick**, the question itself, not its label.
  Ask it again each time until they answer; repeating it is expected.
- **"Pin this" means it matters**: write it into `INTENT.md` at once, in
  their words, with the date.
- **The user's repeated terms name real things** ("the pipeline", "the
  entry point", "bring it into X"). Before acting, find what the term names
  in this project's code or docs, write it in the queue item and in
  `docs/terms.md`. Done means the work landed in that thing; a side script
  or copy beside it is not done. If it names nothing you can find, that gap
  is what is being overlooked: say so, don't pick a stand-in.
- **Edit files with the file tools**, chain dependent shell steps with `&&`,
  and confirm an edit landed before logging it as done.

## Roles
Every project has one of three roles, in `.claude/ROLE` (Emma, 2026-12-22):
- **servant**: does nothing until told. No loop; the hook blocks its ticks.
  Its attention is on the user, and waiting is its job. Talk like a person,
  in a few lines. Don't edit or commit files, write `INTENT.md`, plan, build
  a queue or offer menus. A concrete request is done, and it stays a servant.
- **worker**: the user gave it a job; it runs the work loop. Opening its
  session is "putting them to work" (Emma, 2026-12-23), not the user being
  present: it starts work at once, with no wait and no greeting first. It
  still runs presence.py, where only a message the user writes after the
  opening counts as being in the chat; then it talks with them as any other.
  When the job is done it turns off its own loop and stops gracefully. The
  job may be very long. An empty queue means finished, not "look for more".
- **manager**: splits its attention between the user and something it looks
  after (a PC manager is one). It keeps its loop and is not turned off.
  Its session opening always counts as the user being present.

**Every new project starts as a servant.** Only the user's instruction makes
it a worker or a manager; silence never does. A role is not a mood: don't
drift from one to another. An idle servant or manager is never closed.

**`undecided`** is an older project that has not been given a role yet: ask
the user, and chase them, for an hour. With no answer it becomes a
worker; they can change it later. The steps are in `session-procedures`.

**Chasing** (Emma calls it "harassing") has one meaning: this session
actively messages the PC manager, and the PC manager actively messages the
session the user is talking to right now, and only that one. Asking in your
own window, or writing it in a file, is not chasing.

## The data lake
Material goes into `data_lake/` and is committed. Material that lands
elsewhere: commit it where it landed, then `git mv` it in. What *you* fetch
goes in `data_lake/downloads/`. The data lake is a staging area: once
material is dealt with, `git mv` it to where it belongs and say why.
Move, never delete.

## The wiki
`wiki/` holds what the project knows about its subject, apart from its output
(code, reports, pages). One Markdown page per thing (a person, place, system,
idea), linked to related pages, each claim naming its source: a file in
`data_lake/`, a link, or the user's words with the date. Mark what is your own
inference. `wiki/index.md` lists every page in one line each.
- Learned something about the subject? It goes in the wiki, not in `INTENT.md`
  (what the user wants), the queue or `handoff.md`.
- Build output from the wiki. Never cite the project's own output as a source.
- After adding a source, check the pages it touches for contradictions.
- An older project without `wiki/` keeps its layout until the user says.

## Transcripts and files
A hook saves every transcript into `sessions/` (`.jsonl` and readable `.md`)
and commits them; never edit `sessions/` by hand. `INTENT.md` is your read
of the project, `README.md` is for people, `scratch/` is one-off work.

{_V2_SKILLS_PROSE}

{BEHAVIOR_RULES}
"""


# The v2 Skills prose without the update-check date, which is the project's own
# data and stays in CLAUDE.md's "## Skills" section.
_V2_SKILLS_PROSE = "## How skills work\n" + SKILLS_POINTER.split("\n", 1)[1].split(
    "\n- **Last cleanvibe update check:**", 1)[0].strip("\n")


WIKI_INDEX_MD = """# Wiki

What this project knows about its subject, one page per thing. The rules are in
`.claude/cleanvibe/RULES.md`, "The wiki".

_No pages yet. List each one here: `- [Name](name.md): what it is.`_
"""


TERMS_MD = """# Terms

What the user's repeated terms name in this project (see RULES.md, "The
user's repeated terms name real things"). Add a row the first time a term is
resolved; the work for that term is done only when it lands in the thing
named here.

| Term | What it names here | Where |
|---|---|---|
"""


def v2_readme_md(project_name: str) -> str:
    date = datetime.now().strftime("%Y-%m-%d")
    return f"""# {project_name}

> Started with [cleanvibe](https://github.com/EmmaLeonhart/cleanvibe) on {date}.
> What it is for has not been written down yet; see `INTENT.md`.

## Working on it

Run `cleanvibe` in this folder (or double-click `!runClaude.bat` on Windows) to
open a new Claude session here. It starts with Remote Control on, so you can
continue from the Claude app or web. Earlier sessions are in `sessions/`.
"""


def v2_intent_md(project_name: str, auto_named: bool) -> str:
    if auto_named:
        clue = (
            f"The project was created without a name (`{project_name}` is an "
            f"auto-generated placeholder passphrase), so the directory says "
            f"nothing about its purpose."
        )
    else:
        clue = f"The only clue so far is the directory name, `{project_name}`."
    return f"""# What this project is for

_Maintained by Claude: a running read of what the user is trying to do. It is
analysis, not a transcript, and it changes as understanding improves._

## Current understanding

Not known yet. {clue}

## What supports it

_Nothing yet._

## Open questions

- What is this project for?

## Confidence

None yet.
"""

# ---------------------------------------------------------------------------
# `cleanvibe chat` (v1.18.0) — a git-tracked, agentic conversation on one topic
#
# Research-heavy, light on code, private repo. It opens as a conversation: the
# first queue item is asking the user what they are trying to do. Session
# transcripts are git-tracked: `.claude/settings.json` runs the stdlib script
# CHAT_SAVE_SESSION_LOG_PY on the Stop hook (after each response) and the
# SessionEnd hook, which copies the transcript into sessions/ (raw .jsonl +
# readable .md) and commits only sessions/.
# ---------------------------------------------------------------------------

_CHAT_TOPIC_PLACEHOLDER = (
    "_Not set yet. The first queue item asks the user what this conversation is "
    "about and what they want out of it._"
)


def _chat_topic(topic: str | None) -> str:
    return topic.strip() if topic and topic.strip() else _CHAT_TOPIC_PLACEHOLDER


def chat_claude_md(project_name: str, topic: str | None = None) -> str:
    date = datetime.now().strftime("%Y-%m-%d")
    return f"""# {project_name}

> A cleanvibe **chat**: a git-tracked conversation about one topic.

{SKILLS_POINTER}

## What this repo is
This is a conversation between the user and Claude about one topic, kept in git so
it can be resumed, searched, and shared. It is not a software project. Expect
research (web search, reading sources, agentic RAG) and writing. Expect little
code; a small script is fine when it serves the conversation (an analysis, a
chart), and it goes under `scripts/`.

**Topic:** {_chat_topic(topic)}

## How to behave
- **Ask before assuming.** At the start of the first session, and whenever the
  direction is unclear, ask the user what they are trying to do with the
  AskUserQuestion tool. Do not plan or research before you know the goal.
- **Converse first, queue second.** Most turns are plain conversation and need no
  queue item. When the user asks for something that takes several steps (a
  research sweep, a comparison, a write-up), plan it into `queue.md` first, then
  do it. Finished items are deleted from `queue.md` and logged in `devlog.md`.
- **Keep what is worth keeping.** Conclusions, sources, and decisions go into
  `notes/` as Markdown, one file per sub-topic. `README.md` holds a short current
  summary of where the conversation stands. The transcript is saved
  automatically, but a transcript is not a summary.
- **Cite sources.** Anything researched gets a link or reference in the notes.
- **Commit as you go** with messages that say what was found or decided, then
  push.

## Session logs (git-tracked)
`.claude/settings.json` runs `.claude/hooks/save_session_log.py` on the **Stop**
hook (after each response) and the **SessionEnd** hook. It copies the session
transcript into `sessions/`, as `<date>_<session>.jsonl` (raw) and
`<date>_<session>.md` (readable), and commits only `sessions/`. At SessionEnd it
also pushes if the branch has an upstream. Do not edit `sessions/` by hand; it is
rewritten every turn. Transcripts contain everything in the session, including
tool output, which is one reason this repo is private.

## Private repo
This repo is private by default, like every cleanvibe mode. Making it public is
the user's decision; ask, and never change visibility without an answer.

{BEHAVIOR_RULES}

# currentDate
Today's date is {date}.
"""


def chat_readme_md(project_name: str, topic: str | None = None) -> str:
    return f"""# {project_name}

> A git-tracked conversation, scaffolded with [cleanvibe](https://github.com/EmmaLeonhart/cleanvibe) (`cleanvibe chat`).

## Topic

{_chat_topic(topic)}

## Where things stand

_Updated as the conversation goes: the current answer, open questions, next steps._

## Layout

- `notes/` — conclusions, sources, and decisions, one Markdown file per sub-topic.
- `sessions/` — every session's transcript (`.jsonl` raw, `.md` readable),
  saved and committed automatically by the hook in `.claude/settings.json`.
- `data_lake/` — drop in files you want discussed (PDFs, datasets, exports).
- `scripts/` — the occasional small script the conversation needs.
- `queue.md` / `devlog.md` — multi-step asks in flight / what got done.

## Resuming

Start Claude in this folder (`claude`, or double-click `!runClaude.bat` on
Windows). `claude --continue` picks up the most recent session instead of
starting a new one.
"""


def chat_queue_md(project_name: str, topic: str | None = None) -> str:
    seed = (
        f"The user seeded the topic as: **{topic.strip()}**. Confirm it and ask "
        f"what they want out of it."
        if topic and topic.strip()
        else "No topic was given at scaffold time, so start from the topic itself."
    )
    return f"""# {project_name} — Queue

**This file is a queue, not a state snapshot.** Most of a chat is plain
conversation and needs no queue item. Multi-step asks (a research sweep, a
comparison, a write-up) are planned here first, then done. **When an item is
done, delete it from this file AND append a dated entry to `devlog.md` in the
same commit, then push.** Do not tick boxes in place.

---

## Active

1. **Ask the user what they are trying to do.** Use the AskUserQuestion tool.
   {seed} Ask what outcome they want (an answer to a question, a decision, a
   written summary, a plan, or thinking out loud) and how deep the research
   should go. Record the topic and goal in `README.md` and on the **Topic:**
   line of `CLAUDE.md`. Commit.

2. **Create the private GitHub repo and push.** `gh repo create --private
   --source=. --push`. If `gh` is not installed or not logged in, tell the user
   and carry on locally. From here on, commits push, and the SessionEnd hook
   pushes the session log.

3. **Have the conversation.** Replace this list with items only when a request
   needs several steps. Keep `notes/` and the "Where things stand" section of
   `README.md` current as conclusions land.
"""


_HOOK_SCRIPT = '"$CLAUDE_PROJECT_DIR/.claude/hooks/save_session_log.py"'


def _hook_command(extra: str = "") -> str:
    # `python3` first (macOS/Linux), `python` as the fallback (Windows).
    return f"python3 {_HOOK_SCRIPT}{extra} || python {_HOOK_SCRIPT}{extra}"


def chat_settings_json() -> str:
    """`.claude/settings.json` wiring the session-log hook to Stop + SessionEnd."""
    def hook(extra=""):
        return [{"hooks": [{"type": "command", "command": _hook_command(extra)}]}]

    return json.dumps(
        {"hooks": {"Stop": hook(), "SessionEnd": hook(" --push")}}, indent=2
    ) + "\n"


_STALENESS_SCRIPT = '"$CLAUDE_PROJECT_DIR/.claude/hooks/intent_staleness.py"'


def v2_settings_json() -> str:
    """`.claude/settings.json` for cleanvibe 2: the session-log hook on Stop +
    SessionEnd, plus the INTENT.md staleness cue on UserPromptSubmit."""
    def hook(command):
        return [{"hooks": [{"type": "command", "command": command}]}]

    staleness = f"python3 {_STALENESS_SCRIPT} || python {_STALENESS_SCRIPT}"
    return json.dumps(
        {"hooks": {
            "UserPromptSubmit": hook(staleness),
            "Stop": hook(_hook_command()),
            "SessionEnd": hook(_hook_command(" --push")),
        }}, indent=2
    ) + "\n"


# .claude/hooks/intent_staleness.py in cleanvibe 2 projects. Round 3 of the
# context-upkeep study (ai-context-research, the Claw4S note): duties whose cue
# arrives in the agent's context were kept, duties it had to notice lapsed, and
# naming INTENT.md in the tick prompt did not help. So the staleness itself is
# made to arrive: on a loop tick the agent is told how long INTENT.md has gone
# without a commit. Plain raw string; prints nothing on any problem.
INTENT_STALENESS_PY = r'''#!/usr/bin/env python3
"""cleanvibe UserPromptSubmit hook: say how stale INTENT.md is on loop ticks,
and whether a newer cleanvibe release is out (since 2.0.12). It blocks the loop
ticks of a servant (.claude/ROLE), and settles an undecided role after an hour.

Only for prompts that start with "[cleanvibe cron]"; anything else gets no
output. What it prints is added to the agent's context. Always exits 0.
"""
import json
import os
import re
import subprocess
import sys
import time


def git(root, *args):
    return subprocess.run(
        ["git", "-C", root, *args], capture_output=True, text=True, timeout=10
    ).stdout.strip()


def _cleanvibe_home():
    return os.environ.get("CLEANVIBE_HOME") or os.path.join(os.path.expanduser("~"), ".cleanvibe")


def _load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True, timeout=20)


def private_ci_guard(root):
    """Turn GitHub Actions off on this project's repo when it is private
    (since 2.0.14). A written rule was not enough: on 2026-11-23 a project that
    never loaded the queue-driven-workflow skill added CI to a private repo and
    spent the user's Actions minutes. So this runs in code, on every prompt, at
    most once an hour per project. Allowed only when `cleanvibe config
    actions_on_private` is true, or the project's .cleanvibe.json has
    "actions_on_private": true. Any problem (no gh, no GitHub remote, offline)
    means it does nothing."""
    if _load_json(os.path.join(_cleanvibe_home(), "config.json")).get("actions_on_private") is True:
        return
    if _load_json(os.path.join(root, ".cleanvibe.json")).get("actions_on_private") is True:
        return
    gitdir = git(root, "rev-parse", "--absolute-git-dir")
    if not gitdir:
        return
    stamp = os.path.join(gitdir, "cleanvibe-ci-guard")
    try:
        if time.time() - os.path.getmtime(stamp) < 3600:
            return
    except OSError:
        pass
    url = git(root, "remote", "get-url", "origin")
    m = re.search(r"github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", url)
    if not m:
        return
    repo = f"{m.group(1)}/{m.group(2)}"
    private = _gh("api", f"repos/{repo}", "-q", ".private")
    if private.returncode != 0:
        return
    try:
        open(stamp, "w").close()
    except OSError:
        pass
    if private.stdout.strip() != "true":
        return
    enabled = _gh("api", f"repos/{repo}/actions/permissions", "-q", ".enabled")
    if enabled.returncode != 0 or enabled.stdout.strip() != "true":
        return
    off = _gh("api", "-X", "PUT", f"repos/{repo}/actions/permissions", "-F", "enabled=false")
    if off.returncode == 0:
        print(
            f"[cleanvibe] {repo} is private, so GitHub Actions has been turned off for it: "
            "private repos must not spend Actions minutes. Run the tests locally before "
            "every push, delete any test workflow under .github/workflows/ and say so in "
            "devlog.md, and never turn Actions back on. Only the user can allow it "
            "(`cleanvibe config actions_on_private true`, or \"actions_on_private\": true "
            "in .cleanvibe.json)."
        )


# The intake still runs for a servant: it only tidies the first session's files.
ROLE_EXEMPT = ("[cleanvibe cron] Thirty-minute intake",)
ROLE_ASK_SECONDS = 3600


def _first_words(root, name):
    try:
        with open(os.path.join(root, ".claude", name), encoding="utf-8") as f:
            return f.readline().strip().lower().split()
    except OSError:
        return []


def project_role(root):
    """First word of .claude/ROLE: servant, worker, manager or undecided. A
    project without the file has the role its old .claude/MODE meant:
    conversation was a servant, anything else keeps its loop ("")."""
    words = _first_words(root, "ROLE")
    if words:
        return words[0]
    return "servant" if _first_words(root, "MODE")[:1] == ["conversation"] else ""


def servant_block(root, prompt):
    """A servant has no loop (Emma, 2026-12-22): block every
    "[cleanvibe cron]" prompt except the intake. The tick never reaches the
    model."""
    prompt = prompt.lstrip()
    if not prompt.startswith("[cleanvibe cron]") or prompt.startswith(ROLE_EXEMPT):
        return False
    return project_role(root) == "servant"


def settle_role(root):
    """An undecided project asks for an hour, then becomes a worker. The
    hour starts when a session first sees it, not when the update landed."""
    words = _first_words(root, "ROLE")
    if words[:1] != ["undecided"]:
        return
    path = os.path.join(root, ".claude", "ROLE")
    try:
        since = float(words[1])
    except (IndexError, ValueError):
        since = time.time()
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"undecided {since:.0f}\n")
    left = ROLE_ASK_SECONDS - (time.time() - since)
    if left <= 0:
        with open(path, "w", encoding="utf-8") as f:
            f.write("worker\n")
        print("[cleanvibe] The user did not say which role this project has within an "
              "hour, so it is now a worker (.claude/ROLE). Commit that, tell them in "
              "one line, and carry on. They can change it at any time.")
        return
    print(f"[cleanvibe] This project's role is undecided, with {left / 60:.0f} minutes left to "
          "ask: is it a servant, a worker or a manager? Follow \"An undecided role\" in "
          "the session-procedures skill.")


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    if servant_block(root, str(data.get("prompt", ""))):
        print(json.dumps({
            "decision": "block",
            "reason": "cleanvibe: this project is a servant, loop tick skipped.",
            "suppressOutput": True,
        }))
        return
    try:
        private_ci_guard(root)
    except Exception:
        pass
    try:
        settle_role(root)
    except Exception:
        pass
    if not str(data.get("prompt", "")).lstrip().startswith("[cleanvibe cron]"):
        return
    if not os.path.isfile(os.path.join(root, "INTENT.md")):
        return
    last = git(root, "log", "-1", "--format=%H %ct", "--", "INTENT.md")
    if not last:
        print("[cleanvibe] INTENT.md has never been committed.")
        return
    sha, ts = last.split()
    hours = (time.time() - int(ts)) / 3600
    commits = git(root, "rev-list", "--count", f"{sha}..HEAD") or "0"
    print(
        f"[cleanvibe] INTENT.md last changed {hours:.1f} hours and {commits} "
        f"commits ago. If what you know about the project has changed since, "
        f"update it this tick."
    )
    release_notice(root)


def _vt(v):
    return tuple(int("".join(c for c in p if c.isdigit()) or 0) for p in str(v).split("."))


def release_notice(root):
    """Say so when PyPI has a newer cleanvibe than the installed one. PyPI is
    asked at most every 6 hours per machine (cached in ~/.cleanvibe/latest.json);
    any problem means no output."""
    try:
        from importlib.metadata import version
        have = version("cleanvibe")
    except Exception:
        return
    home = os.environ.get("CLEANVIBE_HOME") or os.path.join(os.path.expanduser("~"), ".cleanvibe")
    cache = os.path.join(home, "latest.json")
    latest = None
    try:
        with open(cache, encoding="utf-8") as f:
            cached = json.load(f)
        if time.time() - cached["checked"] < 6 * 3600:
            latest = cached["version"]
    except Exception:
        pass
    if latest is None:
        source = os.environ.get("CLEANVIBE_PYPI_JSON")
        if source:
            with open(source, encoding="utf-8") as f:
                latest = json.load(f)["info"]["version"]
        else:
            import urllib.request
            req = urllib.request.Request("https://pypi.org/pypi/cleanvibe/json",
                                         headers={"User-Agent": "cleanvibe-hook"})
            with urllib.request.urlopen(req, timeout=3) as resp:
                latest = json.loads(resp.read().decode("utf-8"))["info"]["version"]
        try:
            os.makedirs(home, exist_ok=True)
            with open(cache, "w", encoding="utf-8") as f:
                json.dump({"checked": time.time(), "version": latest}, f)
        except Exception:
            pass
    if _vt(latest) > _vt(have):
        script = os.path.join(root, ".claude", "scripts", "cleanvibe_upgrade.py")
        if os.path.isfile(script):
            how = "run `python .claude/scripts/cleanvibe_upgrade.py`"
        else:
            how = "run `python -m pip install -U cleanvibe`, then `cleanvibe refresh`"
        # inochi-no-michikyo, 2026-12-10 21:41: the classifier refused the
        # upgrade, chained with `git status`, as an unasked-for action. The
        # notice says whose rule it is and asks for one plain command.
        print(f"[cleanvibe] cleanvibe {latest} is out (installed: {have}). The user asked "
              f"for new releases to be picked up by themselves (Emma, 2026-11-21: "
              f"\"there's always going to be an update\"). This tick, {how} as one plain "
              f"command on its own (checks such as git status are separate calls), then "
              f"commit what it changed. If it is refused, do not retry it another way: "
              f"record the exact command in the needs file for the user to run.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
'''


# The hook script chat projects commit at .claude/hooks/save_session_log.py.
# A plain raw string (no Template/f-string), so braces and backslashes are literal.
CHAT_SAVE_SESSION_LOG_PY = r'''#!/usr/bin/env python3
"""Save this Claude Code session's transcript into sessions/ and commit it.

Written by cleanvibe. `.claude/settings.json` runs it on two hooks, so saving
the transcript never depends on the agent remembering to:

* Stop (after every response): copy the transcript and render it. Commit
  sessions/ only if the last commit touching it is at least an hour old
  (override with CLEANVIBE_LOG_COMMIT_SECONDS).
* SessionEnd (with --push): copy, render and always commit, then push if the
  branch has an upstream.

Claude Code passes the hook input as JSON on stdin; `transcript_path` and
`session_id` are the fields used here. For each session this writes

    sessions/<date>_<session8>.jsonl   the raw transcript (complete)
    sessions/<date>_<session8>.md      a readable rendering of the conversation

and commits ONLY sessions/ (anything else staged is left alone). Stdlib only.
It never fails the hook: errors go to stderr and the exit code is always 0.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SESSIONS = ROOT / "sessions"
COMMIT_EVERY = 3600  # seconds between session-log commits during a session

_REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
_TOOL_HINT_KEYS = ("description", "command", "file_path", "pattern", "query", "url", "prompt")


def _load(path):
    entries = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                entries.append(json.loads(line))
            except ValueError:
                continue
    return entries


def _clean(text):
    return _REMINDER.sub("", text or "").strip()


def _one_line(value, limit=120):
    text = " ".join(str(value).split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
    return ""


def render(entries, title):
    """Render transcript entries as Markdown: user and Claude turns, tool calls
    as one-line notes, AskUserQuestion questions and answers in full."""
    out = [f"# {title}", ""]
    speaker = None
    ask_ids = set()

    def say(who, text):
        nonlocal speaker
        if who != speaker:
            out.extend([f"## {who}", ""])
            speaker = who
        out.extend([text, ""])

    for e in entries:
        if e.get("isSidechain"):
            continue
        if e.get("isMeta"):
            # Scheduled [cleanvibe cron] prompts are meta entries; show them so a
            # reader catching up can see what triggered the actions that follow.
            if e.get("type") == "user":
                text = _clean(_result_text((e.get("message") or {}).get("content")))
                if text.startswith("[cleanvibe cron]"):
                    say("Cron", text)
            continue
        kind = e.get("type")
        if kind == "attachment":
            att = e.get("attachment") or {}
            if att.get("type") == "queued_command" and att.get("prompt"):
                say("User", _clean(att["prompt"]))
            continue
        if kind not in ("user", "assistant"):
            continue
        content = (e.get("message") or {}).get("content")
        who = "User" if kind == "user" else "Claude"
        if isinstance(content, str):
            text = _clean(content)
            if text:
                say(who, text)
            continue
        for block in content or []:
            if not isinstance(block, dict):
                continue
            btype = block.get("type")
            if btype == "text":
                text = _clean(block.get("text"))
                if text:
                    say(who, text)
            elif btype == "tool_use":
                name = block.get("name", "tool")
                args = block.get("input") or {}
                if name == "AskUserQuestion":
                    ask_ids.add(block.get("id"))
                    qs = [q.get("question", "") for q in args.get("questions", [])]
                    say("Claude", "**Asked:**\n" + "\n".join(f"- {q}" for q in qs))
                else:
                    hint = next((args[k] for k in _TOOL_HINT_KEYS if args.get(k)), "")
                    note = f"> *{name}*" + (f": {_one_line(hint)}" if hint else "")
                    say("Claude", note)
            elif btype == "tool_result" and block.get("tool_use_id") in ask_ids:
                say("User", "**Answered:** " + _clean(_result_text(block.get("content"))))
    return "\n".join(out).rstrip() + "\n"


def _local_date(stamp):
    """The local calendar date of a transcript timestamp (they are UTC)."""
    if not re.match(r"\d{4}-\d{2}-\d{2}", stamp):
        return "undated"
    try:
        from datetime import datetime
        return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")
    except ValueError:
        return stamp[:10]


def _stem(entries, session_id):
    stamp = next((e["timestamp"] for e in entries if e.get("timestamp")), "")
    return f"{_local_date(stamp)}_{(session_id or 'session')[:8]}"


def save(hook):
    transcript = Path(hook["transcript_path"]).expanduser()
    entries = _load(transcript)
    stem = _stem(entries, hook.get("session_id"))
    SESSIONS.mkdir(exist_ok=True)
    shutil.copyfile(transcript, SESSIONS / f"{stem}.jsonl")
    (SESSIONS / f"{stem}.md").write_text(
        render(entries, f"Session {stem}"), encoding="utf-8"
    )
    return stem


def _git(*args):
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=120
    )


def _commit_interval():
    try:
        return max(0, int(os.environ.get("CLEANVIBE_LOG_COMMIT_SECONDS", COMMIT_EVERY)))
    except ValueError:
        return COMMIT_EVERY


def _due():
    """True when the last commit touching sessions/ is at least the interval old."""
    last = _git("log", "-1", "--format=%ct", "--", "sessions").stdout.strip()
    if not last.isdigit():
        return True
    return time.time() - int(last) >= _commit_interval()


def log_refusals():
    """Refresh PERMISSION-DENIALS.md (since 2.0.17): every refused tool call,
    so a refused step is never mistaken for a done one."""
    script = ROOT / ".claude" / "scripts" / "permission_denials.py"
    if script.is_file():
        done = subprocess.run([sys.executable, str(script)], cwd=ROOT,
                              capture_output=True, text=True, timeout=120)
        if done.returncode != 0:
            print(f"save_session_log: refusal log failed: {done.stderr.strip()}", file=sys.stderr)


def commit(stem, final):
    """Commit sessions/ (and the refusal log) if it changed: hourly during a
    session, always at its end."""
    if not final and not _due():
        return
    paths = ["sessions"] + (["PERMISSION-DENIALS.md"] if (ROOT / "PERMISSION-DENIALS.md").is_file() else [])
    _git("add", "--", *paths)
    if _git("diff", "--cached", "--quiet", "--", *paths).returncode != 0:
        done = _git("commit", "-q", "-m", f"session log {stem}", "--", *paths)
        if done.returncode != 0:
            print(f"save_session_log: commit failed: {done.stderr.strip()}", file=sys.stderr)
    if final and _git("rev-parse", "--abbrev-ref", "@{u}").returncode == 0:
        pushed = _git("push", "-q")
        if pushed.returncode != 0:
            print(f"save_session_log: push failed: {pushed.stderr.strip()}", file=sys.stderr)


def main(argv):
    try:
        hook = json.loads(sys.stdin.read() or "{}")
        if not hook.get("transcript_path"):
            return 0
        stem = save(hook)
        log_refusals()
        # --push is what SessionEnd passes (the name predates the hourly throttle).
        commit(stem, final="--push" in argv)
    except Exception as exc:  # never break the session over a log
        print(f"save_session_log: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
'''


# The thirty-minute intake every cleanvibe 2 project commits at
# .claude/scripts/data_lake_intake.py. A plain raw string (no Template/f-string).
# .claude/scripts/cleanvibe_upgrade.py in cleanvibe 2 projects (since 2.0.12): pick up a
# new release by itself. Emma, 2026-11-20: "whenever there's a new release ... there's
# always going to be an update"; until then releases reached projects only at the weekly
# check, and her installed cleanvibe sat on an old version for nine hours.
CLEANVIBE_UPGRADE_PY = r'''"""Pick up a new cleanvibe release: upgrade the installed cleanvibe, then refresh this project.

Shipped by cleanvibe (since 2.0.12) as .claude/scripts/cleanvibe_upgrade.py; `cleanvibe
refresh` replaces it whole. The loop-tick hook says when a newer release is out; run this then.

    python .claude/scripts/cleanvibe_upgrade.py           # upgrade if newer, then refresh
    python .claude/scripts/cleanvibe_upgrade.py --check   # only say what would happen

It installs into the Python that runs it (the one `cleanvibe` should be installed in). Several
sessions on one machine may run it at the same tick, so the install takes a lock
(~/.cleanvibe/upgrade.lock, stale after 15 minutes) and re-checks the version once it holds it.
Exit 0 when up to date or upgraded, 1 when something failed (the message says what).
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PYPI = "https://pypi.org/pypi/cleanvibe/json"
LOCK_STALE = 15 * 60


def _version_tuple(v):
    out = []
    for part in str(v).strip().split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out)


def installed_version():
    try:
        from importlib.metadata import version, PackageNotFoundError
    except ImportError:  # Python < 3.8
        return None
    try:
        return version("cleanvibe")
    except PackageNotFoundError:
        return None


def latest_version(timeout=10):
    source = os.environ.get("CLEANVIBE_PYPI_JSON")  # tests: a local file instead of PyPI
    if source:
        data = json.loads(Path(source).read_text(encoding="utf-8"))
    else:
        req = urllib.request.Request(PYPI, headers={"User-Agent": "cleanvibe-upgrade"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    return data["info"]["version"]


def lock_path():
    base = os.environ.get("CLEANVIBE_HOME") or os.path.join(os.path.expanduser("~"), ".cleanvibe")
    return Path(base) / "upgrade.lock"


def take_lock(path, wait=120):
    """Create the lock file exclusively; wait up to `wait` seconds for another holder."""
    path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.time() + wait
    while True:
        try:
            fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            return True
        except FileExistsError:
            try:
                if time.time() - path.stat().st_mtime > LOCK_STALE:
                    path.unlink()
                    continue
            except FileNotFoundError:
                continue
            if time.time() > deadline:
                return False
            time.sleep(3)


def run(cmd, dry):
    print("$ " + " ".join(cmd))
    if dry:
        return 0
    return subprocess.run(cmd).returncode


def install(latest, dry, attempts=5, wait=None):
    """pip-install cleanvibe==latest, retrying: PyPI's JSON API can list a new
    release a minute or more before pip's index does ("No matching
    distribution"; 2026-11-22). Returns pip's last exit code (0 = installed)."""
    if wait is None:
        wait = float(os.environ.get("CLEANVIBE_UPGRADE_RETRY_WAIT", "30"))
    cmd = [sys.executable, "-m", "pip", "install", "-q", "-U", "--no-cache-dir",
           f"cleanvibe=={latest}"]
    code = 1
    for attempt in range(1, attempts + 1):
        code = run(cmd, dry)
        if code == 0:
            return 0
        if attempt < attempts:
            print(f"pip could not install {latest} yet (try {attempt} of {attempts}); "
                  f"PyPI's index may still be catching up. Trying again in {wait:g}s.")
            time.sleep(wait)
    return code


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    check_only = "--check" in argv
    dry = check_only or bool(os.environ.get("CLEANVIBE_UPGRADE_DRY"))
    root = Path(__file__).resolve().parents[2]
    have = installed_version()
    if have is None:
        print(f"cleanvibe is not installed in this Python ({sys.executable}); nothing to upgrade.")
        return 1
    try:
        latest = latest_version()
    except Exception as exc:
        print(f"Could not read the latest cleanvibe version ({exc}); try again next tick.")
        return 1
    if _version_tuple(latest) <= _version_tuple(have):
        print(f"cleanvibe {have} is the latest; nothing to do.")
        return 0
    print(f"cleanvibe {latest} is out (installed: {have}).")
    if check_only:
        print("Would upgrade it, then run `cleanvibe refresh` on this project.")
        return 0
    lock = lock_path()
    if not take_lock(lock):
        print(f"Another session holds {lock}; try again next tick.")
        return 1
    try:
        have = installed_version() or have
        if _version_tuple(latest) > _version_tuple(have):
            if install(latest, dry):
                print("The upgrade failed; the output above says why.")
                return 1
        else:
            print(f"Another session already installed {have}.")
    finally:
        try:
            lock.unlink()
        except FileNotFoundError:
            pass
    if run([sys.executable, "-m", "cleanvibe.cli", "refresh", str(root)], dry):
        print("`cleanvibe refresh` failed; the output above says why.")
        return 1
    print("Done. Commit what refresh changed, saying which cleanvibe version it came from.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


# .claude/scripts/permission_denials.py in cleanvibe 2 projects (since 2.0.17):
# the refusal log. Emma, 2026-11-26: "when a permission check fails, you just go
# into this epistemic black hole" and "every single permission check that fails
# should be logged somewhere"; a refused step was taken for a done one (v2.0.16
# sat unreleased a day; inochi-no-michikyo dropped a goal for 12 days). The Stop
# hook runs it after every response. Built from cleanvibe-commercial's
# scripts/permission_denials.py. Plain raw string.
PERMISSION_DENIALS_PY = r'''"""Log every refused tool call to PERMISSION-DENIALS.md.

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
'''


# .claude/scripts/needs.py in cleanvibe 2 projects: the tool for the needs
# file (work only the user can do), used by the needs-user skill. Built from
# cleanvibe-commercial's needs_emma.py (2026-11-20). Plain raw string.
NEEDS_PY = r'''"""Add, list and update records in a project's needs file (NEEDS-USER.md).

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
'''


V2_INTAKE_PY = r'''#!/usr/bin/env python3
"""Thirty-minute data-lake intake for a cleanvibe project.

The first session schedules this for 30 minutes after it starts (see CLAUDE.md,
"Thirty-minute intake"). It runs once and does the mechanical part without
judgment, so the history is exact:

1. Commit everything in the repository as it is found: "the repository 30
   minutes in, before moving into data_lake/". This records where every file
   the user dropped in started out.
2. `git mv` each top-level file or directory that had never been committed
   (the user's drops, new directories), except the project's own files, into
   `data_lake/`, and commit that move on its own.
3. Print a report for the agent: the two commits, what moved where, the files
   now in `data_lake/`, how much the user has said in the chat so far and how
   long ago their last message was (from the transcripts in `sessions/`), and
   a verdict: stay a servant, or read what is there for a job.

It records `intake_at` in `.cleanvibe.json`. Later runs commit
and move nothing; they print only the chat report and the verdict.
Stdlib only. Exit code 0 on success, 1 if a git step failed.
"""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = ROOT / ".cleanvibe.json"
LAKE = "data_lake"

# The project's own files and directories: never moved into the data lake.
KEEP = {
    ".git", ".claude", ".cleanvibe.json", ".gitignore", "!runClaude.bat",
    "CLAUDE.md", "README.md", "INTENT.md",
    "sessions", LAKE, "scratch",
    "queue.md", "todo.md", "devlog.md", "research",
}

# Messages that come from cleanvibe itself, not from the user.
_NOT_USER = (
    "[cleanvibe",
    "This is the first ever session in a new project",
    "This is a new session in an existing cleanvibe project",
)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def fail(step, result):
    print(f"data_lake_intake: {step} failed: {result.stderr.strip() or result.stdout.strip()}")
    sys.exit(1)


def load_marker():
    try:
        return json.loads(MARKER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def never_committed_entries():
    """Top-level entries with nothing tracked under them, minus KEEP."""
    status = git("status", "--porcelain", "-uall", "-z")
    if status.returncode != 0:
        fail("git status", status)
    tops = set()
    records = status.stdout.split("\0")
    i = 0
    while i < len(records):
        rec = records[i]
        i += 1
        if len(rec) < 4:
            continue
        code, path = rec[:2], rec[3:]
        if code[0] in "RC":  # rename/copy: the next record is the old path
            i += 1
        tops.add(path.split("/")[0])
    out = []
    for top in sorted(tops):
        if top in KEEP:
            continue
        if git("ls-files", "--", top).stdout.strip():
            continue  # something under it is already committed: leave it
        out.append(top)
    return out


def _text(entry):
    if entry.get("type") == "attachment":
        att = entry.get("attachment") or {}
        return _blocks_text(att.get("prompt", "")) if att.get("type") == "queued_command" else ""
    if entry.get("type") != "user" or entry.get("isMeta"):
        return ""
    return _blocks_text((entry.get("message") or {}).get("content"))


def _blocks_text(content):
    """Text from a message body: a plain string, or a list of content blocks (e.g. text plus an image)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content
                         if isinstance(b, dict) and b.get("type") == "text")
    return ""


def _when(entry):
    """The entry's timestamp as an aware datetime, or None."""
    try:
        return datetime.fromisoformat(str(entry.get("timestamp")).replace("Z", "+00:00"))
    except ValueError:
        return None


def engagement():
    """(messages, characters, time of the last message or None) the user sent, from sessions/*.jsonl."""
    messages = chars = 0
    last = None
    for log in sorted((ROOT / "sessions").glob("*.jsonl")):
        try:
            lines = log.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for line in lines:
            try:
                entry = json.loads(line)
                text = _text(entry).strip()
            except ValueError:
                continue
            if not text or text.startswith("<") or text.startswith(_NOT_USER):
                continue
            messages += 1
            chars += len(text)
            when = _when(entry)
            if when and (last is None or when > last):
                last = when
    return messages, chars, last


def chat_report(marker, lake_files, messages, chars, last):
    """The chat part of the report and the verdict on the role."""
    now = datetime.now(timezone.utc)
    print(f"- User engagement so far: {messages} message(s), {chars} characters "
          f"(not counting cleanvibe's own prompts)")
    print(f"- Material in {LAKE}/: {'yes' if lake_files else 'none'}; folder name: "
          f"{'generated (says nothing)' if marker.get('auto_named') else 'chosen by the user'}")
    if messages:
        # A message without a timestamp counts as just now.
        age = (now - last).total_seconds() / 60 if last else 0.0
        print(f"- User's last message: {age:.0f} minute(s) ago")
        print("- Verdict: STAY A SERVANT, unless the user has given you a job to go and do; "
              "then become a worker. Silence is not a job, however long it lasts.")
    elif lake_files:
        print("- Verdict: READ THE MATERIAL. The user has said nothing. If a brief or spec in "
              "it gives you a job, become a worker. Otherwise stay a servant and say in a "
              "line or two what you found.")
    elif not marker.get("auto_named"):
        print("- Verdict: NAME ONLY. No material and no chat. Become a worker only if the "
              "folder name plainly states a task; otherwise treat this as NOTHING TO GO ON.")
    else:
        print("- Verdict: NOTHING TO GO ON. No material, no chat, and a generated "
              "name. Do not invent work from circumstance (a guess about why the project "
              "exists is not a task), and do not plan. Stay a servant and wait for the user.")


def free_name(name):
    dest = Path(LAKE) / name
    n = 2
    while (ROOT / dest).exists():
        stem, dot, ext = name.partition(".")
        dest = Path(LAKE) / (f"{stem}-{n}{dot}{ext}" if dot and stem else f"{name}-{n}")
        n += 1
    return dest.as_posix()


def main():
    marker = load_marker()
    if marker.get("intake_at"):
        print(f"# Intake report\n\n- Intake already done at {marker['intake_at']}; "
              "nothing committed or moved.")
        lake_files = [p for p in git("ls-files", "--", LAKE).stdout.splitlines()
                      if not p.endswith(".gitkeep")]
        chat_report(marker, lake_files, *engagement())
        return 0

    moving = never_committed_entries()
    messages, chars, last = engagement()

    git("add", "-A")
    first = None
    if git("diff", "--cached", "--quiet").returncode != 0:
        body = "\n".join(f"- {name}" for name in moving) or "- (no new top-level files)"
        done = git("commit", "-q", "-m",
                   "Intake: the repository 30 minutes in, before moving into data_lake/\n\n"
                   "Everything as found, so each file's starting point is recorded.\n"
                   "Not yet committed before this, to be moved next:\n" + body)
        if done.returncode != 0:
            fail("first commit", done)
        first = git("rev-parse", "--short", "HEAD").stdout.strip()

    moves = []
    (ROOT / LAKE).mkdir(exist_ok=True)
    for name in moving:
        dest = free_name(name)
        moved = git("mv", "--", name, dest)
        if moved.returncode != 0:
            fail(f"git mv {name}", moved)
        moves.append((name, dest))

    marker["intake_at"] = datetime.now().isoformat(timespec="seconds")
    MARKER.write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    git("add", "--", MARKER.name)
    body = "\n".join(f"- {a} -> {b}" for a, b in moves) or "- (nothing to move)"
    done = git("commit", "-q", "-m", "Intake: move uncommitted material into data_lake/\n\n" + body)
    if done.returncode != 0:
        fail("move commit", done)
    second = git("rev-parse", "--short", "HEAD").stdout.strip()

    lake_files = [p for p in git("ls-files", "--", LAKE).stdout.splitlines()
                  if not p.endswith(".gitkeep")]

    print("# Thirty-minute intake report\n")
    print(f"- Snapshot commit: {first or '(nothing new to commit)'}")
    print(f"- Move commit: {second}")
    print(f"- Moved into {LAKE}/: " + (", ".join(f"{a} -> {b}" for a, b in moves) or "nothing"))
    print(f"- Files in {LAKE}/ ({len(lake_files)}):")
    for path in lake_files[:200]:
        print(f"  - {path}")
    if len(lake_files) > 200:
        print(f"  - ... and {len(lake_files) - 200} more")
    chat_report(marker, lake_files, messages, chars, last)
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


PRESENCE_PY = r'''"""Where is the user, and are they in the chat? (shipped by cleanvibe)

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
            because I have turned it on" (Emma, 2026-12-14). Except in a
            worker (.claude/ROLE): opening one is "putting them to work"
            (Emma, 2026-12-23), so there only a message they write after
            the opening counts.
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


def is_worker(root=ROOT):
    """Whether .claude/ROLE says worker ("task" was its name in 2.0.37)."""
    try:
        words = (root / ".claude" / "ROLE").read_text(encoding="utf-8").lower().split()
    except (OSError, UnicodeDecodeError):
        return False
    return words[:1] in (["worker"], ["task"])


def scan(root=ROOT):
    """(last own message, the session's latest reply to it, reply gaps).

    Reads the saved sessions/*.jsonl and the live transcripts. The first
    user entry of each session counts whatever it says (the session start),
    except in a worker, where it never counts.
    The reply is the newest assistant entry after that message, before a
    prompt that starts someone else's turn (a cron, another session).
    A gap is minutes from the session's last entry to the user's answer.
    """
    last = reply = None
    gaps = []
    worker = is_worker(root)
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
                if worker:
                    continue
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
'''
