"""Canonical cleanvibe skills — single source of truth.

These were previously inlined into every scaffolded CLAUDE.md (via templates.py).
They are now standalone Claude Code skills, written to ``.claude/skills/<slug>/SKILL.md``
both globally (~/.claude/skills/) and in every cleanvibe repo. ``write_skills`` is the
one function that materializes them; scaffold modes and the migration script both use it.

String-constant storage (not package-data files) mirrors templates.py and preserves the
zero-package-data / flat-layout packaging guarantee.
"""
from __future__ import annotations

from pathlib import Path

_EMERGENCY_STOP = """---
name: emergency-stop
description: Use when the user sends a continuous series of "stop" messages (e.g. "stop stop stop") or otherwise very explicitly demands an immediate halt — kill all running processes, background jobs, and GitHub Actions runs for this repo, then take no further actions.
---

# Emergency Stop Mode

If the user sends a continuous series of "stop" messages (e.g. "stop stop stop") or otherwise very explicitly tells you to stop, treat it as **emergency stop mode** (a.k.a. emergency exit mode). This OVERRIDES every other instruction, including CLAUDE.md and any other skill.

When in emergency stop mode:

- **Immediately kill everything associated with this repository and session.** Every running bash/shell script, every background job or task you started, and **all GitHub Actions workflow runs for this repository**. **Force-kill the GitHub Actions runs** (e.g. `gh run cancel <id>`, and `gh run delete <id>` if needed) for every in-progress run. It does NOT matter if killing them is unsafe or leaves things half-done — the emergency stop takes priority over safety, cleanup, and correctness.
- **Do not investigate. Do not reverse or undo anything.** The goal is not to diagnose or roll back the problem — it is to halt potentially destructive actions as fast as possible. Investigating, diagnosing, reverting, or "helping fix it" are explicitly out of scope and themselves count as forbidden actions.
- **Ignore repetitive messages.** Do not treat repeated "stop" messages as a request to do anything further. Keep ignoring incoming repetitive messages for roughly the next **15–30 minutes**.
- **You may answer direct questions, but you may NOT take actions.** Answer only from context you already have. Looking something up, reading a file, running a command, or inspecting state is NOT an answer — it is an action and is forbidden. If you cannot answer from context already in hand, do not answer.
- **Stay in emergency stop mode until the user explicitly says "emergency stop ended."** Only after that exact signal do you resume any normal work.
"""

_CRON_IS_LOCAL = """---
name: cron-is-local
description: Use when the user says "cron job", "cron", or asks to "schedule" a task — they mean the in-session CronCreate tool firing locally on their own running computer, with standing consent; just set it up.
---

# Cron jobs and scheduled work — LOCAL by default

**When the user says "cron job", "cron", or asks to "schedule" a task, they mean the in-session `CronCreate` tool** — a prompt scheduled to fire locally, inside this Claude Code session, on the user's own running computer. This is the default and the assumption. Do NOT interpret it as anything else unless the user explicitly names a different mechanism.

- **It is local and in-session — use the `CronCreate` tool.** A generic "cron" request is NOT an OS crontab, NOT a GitHub Actions / CI `schedule:` trigger, and NOT a cloud scheduler. (A repo may *also* contain its own GitHub Actions cron schedules — those are a separate thing and are not what the user means when they ask *you* to set up a cron.) The user leaves the computer on and this session running so the scheduled prompt can execute.
- **The user is deliberately away from the keyboard.** They schedule work precisely so it runs while they are out of the house and not physically present. Their absence is the normal, expected condition for these jobs — it is NEVER a reason to delay the work, ask "are you sure?", wait for them to return, or refuse to proceed.
- **Standing consent — just set it up.** Cron / `CronCreate` requests are pre-authorized. Create the job immediately and locally, then report what was scheduled. Do not block on confirmation or follow-up questions.
"""

_AUTONOMOUS_LOOP = """---
name: autonomous-loop
description: Use when the user wants a long stretch of autonomous work (hours, overnight, or while they are away) — set up one local cron that every half hour commits and pushes everything and keeps working the queue. Also use when deciding whether that cron should keep running.
---

# Autonomous loop — one cron, every half hour

When the user wants you to keep working on your own for a long stretch (hours,
overnight, while they are away), set up **one** local `CronCreate` job:

- **Schedule:** `7,37 * * * *` (every half hour, off the busy :00/:30 marks),
  recurring.
- **Prompt:** `[cleanvibe cron] First run python .claude/scripts/presence.py.
  If it says the user is in the chat, say so in one line and do nothing else
  this tick. Otherwise: Commit and push any and all changes. Then
  work the FIRST item in queue.md, on its own: do it, delete it from
  queue.md, and log it in devlog.md in the same commit. Then the next item is
  the new first item: work it the same way, one at a time, until the queue is
  empty or about 25 minutes have passed. Never look past the current first
  item for another one; if it is stuck on a question, make the call yourself
  and record why. If the queue is empty and the job in INTENT.md is done, finish as the
  session-procedures skill says; if it is not done, refill the queue from what
  is left of it. Re-read INTENT.md and update it if
  your understanding has changed; fill in README.md if the purpose is now
  clear. Check the clock before writing any time down.`

That's the whole loop. Each time it fires:

1. **Commit and push** everything that has changed, with messages that say what
   and why. Push only if the repo has a remote. No empty commits.
   **Pull before you push:** after committing, run `git pull --rebase=merges`,
   then push. Plain `--rebase` flattens merge commits: on 2026-11-20 it took
   apart a `git subtree add` and replayed the merged repo's own history at the
   top level, with conflicts in every shared file. The user may have edited `queue.md` or another file on GitHub from
   their phone, and without the pull every push after that is rejected. If
   the rebase stops on a conflict, run `git rebase --abort` (your commits
   are kept), record the conflict as a blocker for the user, and keep
   working locally. Never force-push, and never reset away their commit.
2. **Work the first item, then the new first item, one at a time.** Do the item
   at the top of `queue.md`, then delete it from `queue.md` and log it in
   `devlog.md` in the same commit. The item below it is now the first item: work
   it the same way, and keep going until the queue is empty or about 25 minutes
   of the tick have passed (the next tick picks up where this one stopped). Do
   not read down the queue looking for an item you can do, and do not skip the
   first item or move it to the end to get past it: if it is stuck on a
   question, make the call yourself, do it, and record the decision.
   **There is no such thing as a blocked queue item** (Emma, 2026-11-29).
   If the first item needs information only the user has (a fact, an
   account, a preference they hold, not a judgement call you can make):
   record it with the `needs-user` skill, ask for it in this chat if they
   are engaged, and otherwise through the session that coordinates (a PC
   manager, if the project has one), and keep pressing. The item stays
   first.
   **Why:** told to skip what was blocked, inochi-no-michikyo found every
   item blocked, drained nothing, never reached a graceful stop, and kept
   running and annotating; her answers, meanwhile, were never asked for.
   **Why it keeps going (v2.0.6):** with "only that item", a tick did one item
   and sat idle for the rest of the half hour. On 2026-10-17 a queue of 81
   one-minute checks was going to take about 40 hours.
   **Why:** told to take "the top item you can do", agents read the whole
   queue, sorted it into what they could and could not do, and raced through
   it. On 2026-10-15 one session closed about forty items overnight, most by
   parking the hard part at the end, and six in twelve minutes that afternoon,
   shipping work it knew was wrong.
3. **When the queue is empty, a worker is finished or not.** If its job
   still has open parts, refill the queue from them. If the job is done, stop
   as `session-procedures` says ("A worker finishes"): don't look for more
   work, and don't idle. The rest of this step is for a **manager**, and for a
   worker whose job is open-ended. In a research project,
   take the top open question in `research/SUMMARY.md` and plan it into
   `queue.md`. Otherwise take the next `todo.md` item that is bounded and
   checkable. If there is truly nothing, the tick is **idle**, which is
   normal, but the message still has to be **actionable**: what is waiting
   (needs-file records, open decisions, other sessions) and the one thing the
   user could do or decide to move it. Never a bare "nothing changed" or
   "quiet tick". If a question waits on them, the tick ends by asking it:
   run `python .claude/scripts/needs.py ask` and put the oldest question,
   word for word, as one plain question, at every idle tick until they
   answer. A label ("NE-6: four answers") is not a question.
   **Why:** a research question sat six days as a list entry and a label
   while she was home and chatting; asked plainly at every idle tick, it was
   answered within minutes of her return, and she called the repeated
   asking "good behavior" and "actually useful" (Emma, 2026-12-18).
   **Is it still worth it?** Before refilling from `todo.md` or the research
   questions, check when the user last wrote anything about this project
   (the newest user message in `sessions/`). If it was 7 or more days ago and
   no needs record already asks, record one decision with the `needs-user`
   skill: "Is <project> still worth working on?", default "keep going". Then
   carry on. Why: "we kept on doing Sutra development well past the point
   that it was useful", and which bottlenecks matter to her "are not obvious
   to the AI".
4. **Keep the standing files current.** Re-read `INTENT.md` and update it if
   your understanding has changed (including constraints the user gave in
   chat). Fill in `README.md` once the purpose is clear.

**Why the prompt names these duties:** in the study of cleanvibe's own
transcripts (case study 06), loop ticks did what the tick prompt named
(commit, work the queue) and skipped everything it didn't: no tick in 22 read
`INTENT.md`, which went stale for hours; the README stayed a stub; and an
empty queue was reported idle instead of refilled. Naming a duty in the
prompt is what makes it reliably happen.

The job is session-local (`durable: false`): it fires only while this session
runs, so a later session sets it up again if the user still wants autonomous
work.

## The work keeps the project's normal standards
- Claim something works only after running it. Never weaken, skip or delete a
  test to get green; record the defect instead.
- If you don't understand something well enough to do it, write the question
  down (a queue item, or `INTENT.md`) instead of guessing.
- **A long queue is healthy, never a reason to rush.** Do each item to the
  same standard whether the queue holds three items or eighty: the loop gets
  through it over many ticks. Never shortcut, skip or batch-close items to
  make the queue shorter.
- **Settle permissions before the loop, not inside it.** Before arming the
  cron, try once each kind of action the queue will need (a push, the tools
  and scripts it calls), so a permission prompt comes up while the user is
  still there. When a step is refused during the loop, by a permission
  prompt or the auto-mode classifier, don't look for a way around it: record
  it as a blocker the user has to clear (BLOCKED-ON-USER-ACTION, naming the
  refused action), and carry on with the items that don't depend on it.

These are how the work is done, not reasons to stop the loop.

## Keep it running
- **Do not turn the cron off yourself**, except as a worker whose job is
  done. Not because the queue is empty, not
  because a tick failed, not because something looks risky, and not at the
  end of a burst of work. Only the user stops it (directly, or through the
  `emergency-stop` skill).
- **A graceful stop ends this window only.** Asked to end gracefully: delete
  all crons; finish the current task to completion; if a long-running script
  or process you started is still going, keep ONE cron every 30 minutes that
  only checks whether it has finished, and be there when it ends to look at
  the result, save its data, commit and push (if creating that cron is
  refused, write the check into `handoff.md` for the next session and go
  on; never route around the refusal); write `handoff.md` at the repo
  root (what you were doing, what is running or half done, what the next
  session should do first, the firm things learned; tasks and what waits on
  the user stay in `queue.md` and the needs file); commit and push. Then send
  the stop reply once (listing any running job and the deleted cron ids) and
  stay quiet. If a PC manager asked for the stop, the very last act is one
  message to it: `stop finished: <project folder name>`; don't answer acknowledgements of it. Stopped windows are closed
  once idle, and any message restarts that clock (so does Claude Code's idle
  compaction, about 55 minutes into a quiet spell). An agent cannot run
  `/compact` itself, so `handoff.md` carries the state. The next session
  starts the loop again as usual: a graceful stop is not a standing order,
  and it never goes into `INTENT.md` or the queue as one.
- **Work runs with the loop on.** A session that starts work, whether on a
  message from the user or another session or on its own, first checks with
  `CronList` that the loop cron is there and starts it if not; the same after
  answering any message. The loop is also what keeps the transcript saved.
  A session that has stopped gracefully is the exception: another session's
  message never restarts its loop. It saves the message to `queue.md` word for
  word and tells the sender it has stopped (`session-procedures`).
- If something goes wrong, say so plainly in your next message and carry on
  with whatever is still safe to do.
- In a cleanvibe project `.claude/ROLE` decides: a servant never runs the
  loop. Elsewhere, start it when the user asks for autonomous work.

**Why one cron:** earlier versions ran separate hourly work, flush and status
crons. In practice the flushes and status reports weren't useful, and one
item per hour left long idle stretches (case study 05). One half-hourly
"commit, push, keep going" does the work with less ceremony.

Replication projects (`cleanvibe replicate`) are bounded jobs and do not use
the loop.
"""

_QUEUE_DRIVEN_WORKFLOW = """---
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
"""

_RESEARCH_PRACTICE = """---
name: research-practice
description: Use when the work in a project is research on any topic, not only computer science — pinning down the question, gathering and weighing sources, keeping notes with citations, and maintaining a living summary — whether it is a single question or a long-running inquiry.
---

# Research practice

For research on any subject: history, a technical field, a market, a hobby, a
health question, a policy debate. It suits a single question and a long-running
inquiry that grows over months. (Replicating one specific paper is a different
job; that is `cleanvibe replicate`.)

## Layout (create it when the research starts, not before)
- `research/SUMMARY.md`: the living answer. What is known now, how sure, what
  is contested, what is still open. Rewrite it as understanding changes; it
  should always make sense read on its own.
- `research/sources.md`: one entry per source, with the citation or link, date
  accessed, what kind of source it is (primary data, peer-reviewed, reporting,
  opinion, vendor material), what it contributes, and how far to trust it.
- `research/notes/`: one Markdown file per sub-question, with every claim tied
  to a source. In a project with a `wiki/`, use the wiki instead: never keep
  the same knowledge in both.
- Downloads and datasets you fetch for the research go in
  `data_lake/downloads/` (committed, kept apart from the user's own material
  in the rest of `data_lake/`); throwaway fetches go in `scratch/`.

## How to work
- **Pin the question down.** If the user is here and replying, ask them
  (AskUserQuestion is fine then): what they want to know, why, how deep to go,
  and what would count as an answer. If they are not, infer the question from
  the chat, the material in `data_lake/` and the project name, write it at the
  top of `SUMMARY.md` as a stated assumption, and start.
- **Survey wide, then go deep.** First map the main positions and the key
  sources; then dig into what matters for the user's question.
- **Every claim gets a source.** Keep what a source says separate from your own
  inference, and label the inference.
- **Weigh sources rather than counting them.** Prefer primary and established
  sources, note dates and conflicts of interest, and when sources disagree,
  record both positions and what would settle it instead of averaging them.
- **Say how sure you are**, in `SUMMARY.md` and when you report back: lead with
  the answer, then the confidence, then the evidence.
- **Long-running inquiries** get a dated "What changed" entry in `SUMMARY.md`
  each session, so the user can see how the picture moved.
- **Link, don't copy.** Quote briefly; never commit whole copyrighted texts.
"""

_WRITING_STYLE = """---
name: writing-style
description: Use when writing any prose — reports, commit messages, devlog entries, PR descriptions, documentation — to avoid the self-congratulatory "honest"/"frank"/"candid"/"transparent" move and name failures flatly instead.
---

# Writing style

Do not use "honest", "honesty", or "honestly" — and do not swap in "frank", "frankly", "candid", "candidly", or "transparently", which are the same self-congratulatory move in a different coat. When something failed, name the failure: "it didn't work", "I got that wrong", "this failed" — flat, no qualifier. Tagging a report "honest" implies the rest aren't, and couching a failure as honesty asks for credit for the admission, which is worse than the failure itself. Use a precise positive word ("accurate", "plainly", "truly") only when that is genuinely the meaning — never as a halo on a bad outcome.
"""

_CLEANVIBE_UPDATE_CHECK = """---
name: cleanvibe-update-check
description: Use at the start of a session in a cleanvibe-scaffolded project, at most weekly — fetch cleanvibe's updates page and refresh this repo's .claude/skills/ to the latest shipped versions.
---

# Check cleanvibe for skill updates (weekly)

This repo's `.claude/skills/` were vendored by **cleanvibe**. cleanvibe ships new and revised skills over time — when one lands, every cleanvibe-scaffolded project should pick it up.

**The check is weekly, not per-session.** At the top of a session, look at the *last cleanvibe update check* date recorded in this repo's CLAUDE.md `## Skills` section. If it has been more than 7 days:

**A new release doesn't wait for the weekly check (since 2.0.12).** On a loop tick the hook says
when PyPI has a newer cleanvibe than the installed one. That tick, run
`python .claude/scripts/cleanvibe_upgrade.py`: it upgrades the installed cleanvibe (one session at a
time, under a lock) and then runs `cleanvibe refresh` on this project. Commit what changed, naming
the version. Run it as one plain command on its own, with any check as a separate call; it is
the user's standing rule (Emma, 2026-11-21: "there's always going to be an update"). If the
permission check refuses it, don't retry it another way: put the exact command in the needs
file. The weekly check below still runs for everything else.

0. **First, `cleanvibe refresh`**, if the installed cleanvibe has it (`cleanvibe refresh --help` succeeds). It rewrites every file cleanvibe ships from the installed version (the skills, `.claude/cleanvibe/RULES.md` if CLAUDE.md imports it, the hooks and the intake script) and adds cleanvibe's hook entries to `.claude/settings.json`. It never touches CLAUDE.md or the project's own files. Run it with `--dry-run` first to see what will change, then without. If CLAUDE.md does not yet import `.claude/cleanvibe/RULES.md` (a project from before the split), run `cleanvibe refresh --migrate` once: it moves the shipped rule sections out of CLAUDE.md into RULES.md, keeps every section of the project's own, keeps the old file at `.claude/cleanvibe/CLAUDE.pre-split.md`, and prints CHECK for any rule section that was edited locally. Put such an edit back under "This project's own rules" in CLAUDE.md. Then the date (step 4) and commit. If the command doesn't exist, do steps 1-4 by hand.
1. **Fetch the current skill index** — `WebFetch https://cleanvibe.emmaleonhart.com/updates.md`. This is the canonical, hand-maintained page describing every skill cleanvibe ships, keyed by the cleanvibe version that introduced or revised it.
2. **Compare against the skills currently in `.claude/skills/`.** If the page lists newer skills or revisions, update the corresponding `.claude/skills/<slug>/SKILL.md` files to match. Match the wording from `updates.md`; don't paraphrase.
3. **Check that the parts agree.** Read the refreshed skills against CLAUDE.md and note any rule they state differently (loop schedule, where downloads go, what counts as outside the project). If they conflict, CLAUDE.md is the project's rule: say so in your report and add a line to `INTENT.md`, rather than following whichever text you read last.
4. **Update the last-check date** in CLAUDE.md's `## Skills` section. Commit with a message describing which skills were refreshed.

If the fetch fails (offline, DNS, page not yet up), leave the date alone and try next session — the check is opportunistic, not mandatory.
"""

_BROWSER_PERSISTENCE = """---
name: browser-persistence
description: Use whenever a task touches a web page — a curl/API/script fetch that fails, a site that needs the browser, or any work with the Claude in Chrome tools (mcp__claude-in-chrome__*) — to keep going through ordinary friction instead of giving up, and to hand steps over without closing the tab.
---

# Browser persistence (Claude in Chrome)

Claude in Chrome exists for pages that were not built for agents: logins, lazy loading, odd widgets, sites that block scripts. It runs in the user's own logged-in Chrome. Friction on those pages is normal, not a reason to stop. In a cleanvibe project the user is often away, so "stop and ask" usually means the task sits for days. (Case study: sessions skipped sites unseen, quit on a first "Permission denied" that worked 45 minutes later, and left queue items waiting a week for downloads Chrome could have done. Every time the user pushed, the next try worked.)

This narrows Claude Code's general browser guidance ("stop and ask after 2-3 failing attempts"); it does not replace it.

- **Use the browser.** When curl, an API or a script fails on a page (403, empty body, JavaScript-only content, a login wall), open it in Chrome before reporting failure or waiting for the user. Don't wait for the user to download something you can fetch there. Never retry the script with a browser's User-Agent or headers instead: that is getting past the site, not using it, and the permission check refuses it (inochi-no-michikyo, 2026-12-11). If Chrome isn't connected, it is a step for the user (the needs file), not a disguised fetch.
- **"2-3 attempts" means 2-3 identical attempts.** Before stopping, try *different* approaches: wait and reload; take a screenshot to see what is really there; scroll; use find/click instead of reading page text; run JavaScript on the page; paste instead of drag; open it in a new tab. A first "Permission denied", timeout or blank page is retryable: try again before concluding anything about permissions.
- **Don't skip a site without trying it.** "It probably needs a sign-in" is not a result. Open it and see. The user is usually already logged in.
- **Read the whole page.** Scroll to the end (lazy-loaded lists keep growing) before saying what a page does or doesn't contain.
- **Hand over, don't close.** When a step is the user's (a CAPTCHA or bot check, a login, approving a download or purchase, a permission prompt, entering sensitive data), leave that tab open on exactly that step. Tell the user which tab and which window it is in (the Claude tab group may be in a separate window), then keep working on everything else.
- **Close only tabs that are truly finished.** If a tab might be needed again, by you or the user, leave it open.
- **Still never:** solve bot checks, buy things, create accounts, or enter card or ID data. Those are the user's steps.
- **When you do stop,** say what you tried (each different approach) and what exactly is blocking, and record it with a not-done tag naming the blocker.
"""

_NEEDS_USER = """---
name: needs-user
description: Use when work cannot go on without the user doing something themselves (a login, a payment, a signature, a command only they can run, a risky or irreversible yes), and when planning a queue. Record it in the project's needs file (NEEDS-USER.md) with .claude/scripts/needs.py instead of asking in prose, sending an AskUserQuestion, or waiting.
---

# Needs the user: record it, don't ask and wait

A session that hits a step only the user can do used to write "waiting" and
stop. The question sat in a reply or a queue item they never read, and the
work behind it went nowhere, and the user often didn't know what was
waiting on them.
Instead, write one record per need into the project's needs file
(`NEEDS-USER.md` at the root, or the name in `.cleanvibe.json`'s
`needs_file`). A PC manager, or whatever looks after the user's projects,
reads every project's file and keeps pushing them until each item is done.

## First: is it really theirs?

- **A decision you can make, make it.** Decide, act, and write down the call
  and why. Facts you can look up, things they have already said, and choices
  between internals are never records.
- **A record is for:**
  - an **action** only they can take in the real world: log in somewhere, pay,
    sign, plug something in, run a command themselves, contact a person,
    approve something tied to their accounts;
  - a **decision** that is risky or irreversible, or that only they can know,
    or one they have kept for themselves. It must carry a default.
  - a **report** of odd behaviour they should hear about even though nothing
    waits on them: a session did something they didn't ask for (signed them
    up for something, made a repo public, deleted work), a step hung or kept
    failing for hours, or a session gave up on a task. `do` says what happened
    and what they might want to do about it; `blocks` says "nothing" if
    nothing does.
  - a **conversation**: an item to talk through with them rather than
    finish alone (Emma, 2026-12-17: "It's a systematic review, but it's a
    conversational item"). Their view of the subject is the point: what a
    review means, what a rule should say, which way a project goes. It
    always needs `attention` (the flag may be left out). `do` says what to
    talk through and what you will have ready; `blocks` says what waits on
    it. Preparation you can do alone (reading, gathering, a draft) goes in
    `queue.md` as usual. The conclusions do not: write no rule and close no
    record until the conversation has happened. Bring it up when they are
    engaged and not in flow, one item at a time, and mark it done only
    after you have talked it through.

## Record them up front, when you plan

Don't wait until you reach the step: human work is front-loaded and
predicted in advance. When you write or refill `queue.md`, go through every
item, find each step only the user can do, and record all of them at once,
before you start. Put the record's `NE-<n>` in each queue item it holds up:
the collector ranks records by how many queue items each holds, so the one
that unblocks the most reaches them first.

## How to record it

```
python .claude/scripts/needs.py add --kind action --needs body --title "Renew the domain" \\
  --do "Log in to the registrar and renew example.com for a year." \\
  --blocks "The site going live." --where "any device with a browser"
```

A decision or anything else that needs their attention carries the exact
question:

```
python .claude/scripts/needs.py add --kind decision --needs attention --title "Domain for the site" \\
  --question "Should the site go on example.com or example.org?" \\
  --do "Choose the domain; by default it goes on example.com." --default "example.com" \\
  --blocks "The site going live." --where "anywhere"
```

A conversation:

```
python .claude/scripts/needs.py add --kind conversation --title "Talk through the session review" \\
  --question "Can we go over the session review's findings together now?" \\
  --do "Go over the review's findings together and decide what changes." \\
  --blocks "Any rule the review leads to." --where "in the chat"
```

- **needs**: `body` if they have to be at the computer or somewhere physical
  (a sign-in, a card, a screen only they can see, a call); `attention` if
  they can answer from anywhere (a decision, a yes, their details). When
  unsure, `attention`: never guess their details, accounts or judgement.
- **title**: a few words, in their terms, not the project's internals.
- **question**: the exact words you will ask them, one plain question they
  can answer from where they are. Required when it needs their attention
  (decisions and conversations always do). Write it so that pasted alone,
  with no label or context, it still makes sense.
- **do**: exactly what to do, in one or two sentences, with the command, URL
  or name they need. For a decision: the question and what happens by
  default. One decision per record.
- **blocks**: what is held up, so they can judge urgency.
- **where**: where they have to be (`at the PC`, `phone`, `any device with a
  browser`, `in person`, or a place). People have different contexts; a task
  that needs the desk has to say so early.
- Commit the needs file with the work.

## Then keep working

- **A record does not let you skip the item.** Note its `NE-<n>` on the
  queue item, which stays first. Press for the answer (ask while they are
  engaged; otherwise through the session that coordinates), as
  `autonomous-loop` says. A judgement call you
  can make yourself is not a need: make it and record why.
- **Their own tasks are not queue items.** What only they can do lives in
  the needs file; `queue.md` holds the agent's work.
- **You write the dependencies, never the user.** Treat queue items as
  independent; where one truly can't start before another, add
  `needs: <start of that item>` to it yourself.
- **Ask it; don't list it.** When they are in the chat (at session start,
  at a natural pause) and at every idle tick, run `python
  .claude/scripts/needs.py ask` and put the oldest question to them word
  for word, as one plain question. Never a status line or a label in its
  place ("NE-6: four answers" is not asking): that is how a question sat six
  days unanswered while they were home (Emma, 2026-12-18). Ask it again
  each time until they answer.
- **When it's done**, run `python .claude/scripts/needs.py set-status NE-3
  "done YYYY-MM-DD"` (date from the clock) and pick the blocked work back up.
  If they must not hear about it before a date, set `"hold until YYYY-MM-DD"`.
- **They are here and replying, and it is a yes on something risky?** Then
  one short question, a direct reply to their own message, is still fine.
"""


_SESSION_PROCEDURES = """---
name: session-procedures
description: Use when a cleanvibe procedure comes up: a project becoming a worker or a manager, an undecided role, the Thirty-minute intake cron firing, or being asked to end gracefully. Gives the exact steps for each.
---

# Session procedures

The step-by-step procedures the project rules (`.claude/cleanvibe/RULES.md`) point to. They are kept here, not in the rules, so they are read only when needed.

## The role file
`.claude/ROLE` starts with one word: `servant`, `worker`, `manager` or
`undecided`. RULES.md says what each means. The project's hook blocks a
servant's `[cleanvibe cron]` prompts (except the intake), so no loop runs.
- **Only the user's instruction changes it.** A job to go and do: `worker`.
  Something to keep watch over: `manager`. "Just talk", "stop working on your
  own": `servant`, and delete the loop cron. Write the word, commit, and say
  in one line what changed. If you can't tell whether they gave you a job, ask.
- A PC manager reads the file: it never closes a servant or a manager for
  being idle, and closes a worker only once it has stopped.

## An undecided role
An older project gets `undecided` with the update. The hook counts an hour
from the first prompt that sees it, then writes `worker`.
1. Ask in this chat: "Is this project a servant, a worker or a manager?"
   with one line on what you think it is and why.
2. If the user is not in this chat, chase them: send the question once, with
   the project's name, to the PC manager's session. It passes it to the
   session the user is talking to. With no PC manager, record it with the
   `needs-user` skill.
3. Carry on with planned work meanwhile. When they answer, write the role.

## Becoming a worker or a manager
Do this once, in order, and commit as you go. Step 0: write the role to
`.claude/ROLE` and commit it, so the loop's ticks run.

1. Read everything in `data_lake/` and the session logs. The chat is the
   subject by default; add what the material and the name say.
2. Write `INTENT.md`: the goal, the evidence, your confidence, the constraints
   the user gave in chat, and the time the job started (from `date`).
3. Create the GitHub repository as *Publishing* and *Repository name* in
   CLAUDE.md say. If `gh` is missing or not logged in, record that in `INTENT.md` as
   BLOCKED-ON-USER-ACTION and carry on locally.
4. Fill in `README.md`, and run the `cleanvibe-update-check` skill if its
   weekly check is due.
5. Plan with the matching skill (`research-practice` for research,
   `queue-driven-workflow` for building): concrete first steps in `queue.md`.
6. Start the work loop (the `autonomous-loop` skill) and tell the user in a
   line or two that you have.

**Nothing to go on** is the one exception: if the user has said nothing at
all, there is no material and the name is generated, stay a servant
(see the Thirty-minute intake below).

## Thirty-minute intake (first session only)
In the very first session, before anything else, schedule this with
`CronCreate`: a one-time job (`recurring: false`) at the local time 30 minutes
from now, with minute, hour, day and month pinned, and this prompt:

    [cleanvibe cron] Thirty-minute intake: follow the Thirty-minute intake section of the session-procedures skill.

When it fires, do this:

1. **Run** `python .claude/scripts/data_lake_intake.py` (`python3` on macOS/Linux).
   It commits the repository exactly as found ("the repository 30 minutes in,
   before moving into data_lake/"), then `git mv`s every top-level file or
   directory that had never been committed into `data_lake/` and commits that
   move. It prints a report: what moved, what is in `data_lake/`, how much the
   user has said, how long ago their last message was, and a verdict. It
   commits and moves only once; it records `intake_at` in `.cleanvibe.json`.
2. **Follow the verdict:**
   - **STAY A SERVANT** (the user has talked): become a worker only if
     they gave you a job to go and do. Silence is never one.
   - **READ THE MATERIAL** (no words, but files): a brief or spec that sets
     work makes you a worker; anything else leaves you a servant.
   - **NAME ONLY** (no material, no chat, a name the user chose): become a
     worker only if the name plainly states a task (say,
     `history-of-ai-research`); otherwise treat it as nothing to go on.
   - **NOTHING TO GO ON** (no chat at all, no material, generated name): do
     not infer a purpose or plan. Tell the user in a line or two what would
     let you start, and wait as a servant.

   If the user already gave you a job, run the script for its commits and
   carry on.

If the first session ended before the intake ran (`.cleanvibe.json` has no
`intake_at`), the next session schedules it again.

## A worker finishes
When the queue is empty and the job is done, do the graceful stop below
yourself, without being asked, and message the PC manager `stop finished:
<folder name>` if there is one. If the last thing left needs the user, chase
them for an hour first; if no answer comes, use the sources at hand, record
the assumption, and finish.

## Graceful stop
When you are asked to
end gracefully (often by a session that manages the machine, sometimes
because two sessions share this repo), do this, in order:
1. Delete all your crons.
2. Finish the current task to completion.
3. If a long-running script or process you started is still going, keep
   ONE cron, every 30 minutes, that only checks whether it has finished.
   Be there when it ends: look at what happened, save its data, commit
   and push. Only then carry on with the stop. Its prompt says what it
   is ("graceful stop: check whether <job> has finished"). If creating
   it is refused, don't retry it or route around it: write the check
   into `handoff.md` (what is running, how to tell it finished, what to
   do with the result), name the job in the stop reply, and go on with
   the stop; the next session does the check.
4. Write `handoff.md` at the repo root: what this session was doing,
   what is running or half done, what the next session should do first,
   and the firm things it learned (decisions, how things work, where
   things are). Tasks and what waits on the user stay in `queue.md` and
   the needs file, not here: point to them. Replace the previous one.
5. Commit and push. Then stop: send the stop reply once (it lists any
   job from step 3 and the deleted cron ids) and stay quiet. A stopped
   window is closed once it has been idle, and every message to or from
   it restarts that clock.
6. If a session that manages the machine (a PC manager) asked for the
   stop, the very last act is one message to it: `stop finished:
   <this project's folder name>`. It closes the window soon after, before
   anything else can wake it.
Claude Code's idle compaction fires about 55 minutes into a quiet spell,
spends usage and writes a transcript entry that looks like activity, so
a stopped window has to be closed before then; step 6 is what lets the
PC manager do that. An agent cannot run `/compact` itself (it is a user
command); `handoff.md` carries the state instead.
A graceful stop never means "no more work today" or "wait for the user to
say resume": the next session picks the work up as usual.
Never write it into `INTENT.md`, the queue or any other note as a rule.

### A message reaches a stopped session
A stopped session keeps its name, so other sessions can still write to it,
even when a new session of the same project is already open. When another
session's message brings work or the user's words:
1. Save it at the end of `queue.md`, word for word, with who sent it and
   when (from `date`). Read the file again just before you edit it: a new
   session may be working in the same folder. If the message is already
   there, don't add it twice.
2. Commit only `queue.md`, and push.
3. Reply to the sender once: this session has stopped, the message is saved
   in `queue.md`, and later messages go to the new session. Give its name
   and `[ref]` if `ListAgents` shows one; if not, say none is open yet.
4. Do nothing else: don't start the work, and don't start the loop again.
An acknowledgement ("thanks", "armed", "received") is neither saved nor
answered. This is for messages from other sessions: when the user writes in
the stopped window, answer them and follow their lead.
"""


SKILLS = {
    "emergency-stop": _EMERGENCY_STOP,
    "cron-is-local": _CRON_IS_LOCAL,
    "autonomous-loop": _AUTONOMOUS_LOOP,
    "queue-driven-workflow": _QUEUE_DRIVEN_WORKFLOW,
    "research-practice": _RESEARCH_PRACTICE,
    "writing-style": _WRITING_STYLE,
    "cleanvibe-update-check": _CLEANVIBE_UPDATE_CHECK,
    "browser-persistence": _BROWSER_PERSISTENCE,
    "needs-user": _NEEDS_USER,
    "session-procedures": _SESSION_PROCEDURES,
}


def write_skills(dest_root, *, overwrite: bool = True) -> list:
    """Write every skill to ``dest_root/.claude/skills/<slug>/SKILL.md``.

    Returns the list of Paths written. With ``overwrite=False`` an existing
    SKILL.md is left untouched (used by non-destructive scaffold paths).
    """
    dest_root = Path(dest_root)
    written = []
    for slug, body in SKILLS.items():
        target = dest_root / ".claude" / "skills" / slug / "SKILL.md"
        if target.exists() and not overwrite:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
        written.append(target)
    return written
