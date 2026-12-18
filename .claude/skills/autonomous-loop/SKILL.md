---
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
  and record why. If the queue is empty, refill it
  from the open questions. Re-read INTENT.md and update it if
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
3. **When the queue is empty, refill it before idling.** In a research project,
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
- **Do not turn the cron off yourself.** Not because the queue is empty, not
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
- If something goes wrong, say so plainly in your next message and carry on
  with whatever is still safe to do.
- In a cleanvibe project, the switch to work mode in CLAUDE.md decides when
  the loop starts: the user says to start working, or an hour passes without
  a message from them. Elsewhere, start it when the user asks for autonomous
  work.

**Why one cron:** earlier versions ran separate hourly work, flush and status
crons. In practice the flushes and status reports weren't useful, and one
item per hour left long idle stretches (case study 05). One half-hourly
"commit, push, keep going" does the work with less ceremony.

Replication projects (`cleanvibe replicate`) are bounded jobs and do not use
the loop.
