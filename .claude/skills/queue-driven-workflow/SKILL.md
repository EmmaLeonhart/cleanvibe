---
name: queue-driven-workflow
description: Use when the work in a cleanvibe project is software development or any other multi-step build — plan into queue.md first, the todo.md → queue.md → devlog.md flow, delete-don't-check completion, task-tool mirroring, and tests/CI discipline.
---

# Queue-driven workflow (development practice)

In a cleanvibe 2 project nothing is set up for this in advance. When the work
turns into building something over several steps, create `queue.md`, `todo.md`
and `devlog.md` if they don't exist yet, and work this way from then on.

## Workflow Rules
- **Commit early and often.** Every meaningful change gets a commit with a clear message explaining *why*, not just what.
- **Plan into `queue.md` first, then execute.** When entering planning mode (or doing any non-trivial multi-step work), the FIRST action is to write the plan into `queue.md` as concrete items. Only then begin executing. This means an interrupted session can resume from the queue — the plan does not live only in chat context.
- **Finishing an item = delete from `queue.md` + append to `devlog.md`, then commit and push.** When a queue item is done, **delete the item from `queue.md`** and **append a dated entry to `devlog.md`** recording what was completed, in the *same commit as the work*, then push (if the repo has a remote). Never mark an item done in place (no `[x]`, no "✓", no "DONE"). `queue.md` only ever holds not-yet-done work; `devlog.md` is where "done" lives.
- **Before deleting an item that uses one of the user's own terms** ("the pipeline", "bring it into X"), check that the change touches what `docs/terms.md` (or the item) says that term names. If it went into a side script or a copy instead, the item is not done: leave it in `queue.md`, tagged NEEDS-INVESTIGATION.
- **Mirror `queue.md` into the task tool.** TaskCreate items as you add them to queue.md; mark `in_progress` when starting; `completed` when done. The two views must not drift.
- **Keep CLAUDE.md up to date.** As the project takes shape, record architectural decisions, conventions, and anything needed to work effectively in this repo.
- **Update README.md regularly.** It should always reflect the current state of the project for human readers.

## Queue and longer-horizon work
- **`queue.md`** — what's being worked on right now. Items get deleted on completion; do not leave checkmarks or status indicators behind. If it's not in `queue.md`, it's not in scope for the current session.
- **`todo.md`** — the **long-term horizon** of the project. Multi-session goals, architectural ambitions, future capabilities. Items in `todo.md` are *abstract*: they describe a destination, not a step. When work begins, an item is pulled from `todo.md`, decomposed into concrete executable steps in `queue.md`, mirrored into the task tool, and executed. As `queue.md` drains, refill it from the next `todo.md` item.
- **`devlog.md`** — where **"done" lives**. Every finished queue item is deleted from `queue.md` and appended as a dated entry here, in the same commit as the work. Releases (tag + one-line note) and notable milestones also go here.
- **Flow:** `todo.md` (abstract horizons) → `queue.md` (concrete steps) → task tool (in-flight work) → `devlog.md` + `git log` (history). Items only ever flow forward.
- **A long queue is healthy.** It is never a reason to rush, cut corners, or close items early: each item gets the same care whether there are three or eighty, and the queue drains over as many ticks as it takes.
- **`queue.md` holds only work this agent can drain.** What only the user can do goes in the needs file (`needs-user`); work they have stopped, and someday work, goes in `todo.md`; work that can't start before a date waits in a one-shot cron or `todo.md`, not at the top of the queue. "Move it all into the queue" never brings stopped work back in. A queue the user can read at a glance, and that drains, is the point (Emma, 2026-11-29: inochi's queue held ~364 items of a review she had stopped, and her current requests sat at the bottom).
- **`queue.md` contains only the items themselves.** No instructions on how to use the file, no headings or notes about where items came from or who said what, no done-lines: when the work is done, the file is literally empty. How to use it lives in this skill and CLAUDE.md, never in `queue.md`; where an item came from goes in the item's own text if it matters, or in `devlog.md`. (Emma, 2026-12-04: inochi-no-michikyo's and personal-branding's sessions wrote their own rules and provenance notes into `queue.md`, which made the queue less executable.)
- **When to stop and hand back:** `queue.md` is empty, what is left in `todo.md` is still too abstract to break down, and tests pass (and CI, if the project runs it).

## Testing
- **Write unit tests early.** As soon as there is testable logic, create a test file. Use `pytest` for Python projects or the appropriate test framework for the language in use.
- **CI only where it costs nothing, or where this machine allows it.** A public repo gets a simple `.github/workflows/ci.yml` that runs the tests on push and pull request. A **private** repo gets no CI workflow unless `cleanvibe config actions_on_private` prints `true`: private repos spend the user's GitHub Actions minutes. Check the visibility with `gh repo view --json visibility`. Without CI, run the full test suite locally before every push. If a private repo already has a workflow that runs tests on push or pull request and the setting is off, delete it and say so in `devlog.md`; ask before touching any other workflow (Pages, publishing).
- **Keep tests passing.** Do not commit code that breaks existing tests. If a change requires updating tests, update them in the same commit.
