# cleanvibe — skill / template update index

This page is the canonical, hand-maintained index of every skill, section, and
convention that cleanvibe currently ships. Every generated `CLAUDE.md` carries
a `## Skills` pointer naming this page; the `cleanvibe-update-check` skill reads
it weekly.

**How to read this page (v1.14.0+).** As of **v1.14.0** the workflow behaviors
ship as standalone **skills** under `.claude/skills/`, not as inlined `CLAUDE.md`
prose. Entries are keyed by the cleanvibe version that introduced or revised a
skill. If a `.claude/skills/<slug>/SKILL.md` is older than what's described here,
update that file to match the wording here; don't paraphrase. Then bump the
*Last cleanvibe update check* date in the repo's `## Skills` section and commit
with a message naming which skills were refreshed.

(Historical: before v1.14.0 these same behaviors were inlined `CLAUDE.md`
sections and the check folded new *sections* into `CLAUDE.md`. The pre-v1.14.0
entries below are kept as a record; their content now lives in the skills.)

**Scope.** Skills are vendored into every cleanvibe 2 project and every
`legacy` `new`, `convert`, `clone`, `research`, `original` and `chat` project. `cleanvibe replicate` projects are a bounded
paper-replication workflow with their own definition of done and are not
auto-vendored the skill set. The `autonomous-loop` (three-cron) skill is itself
self-exempting for replication-style bounded work.

---

## v2.0.39 (2026-12-26) — what a stopped session does with a late message

A session that has stopped gracefully keeps its name, so other sessions' messages
can still reach it after a new session of the same project has opened.

- **It saves the message** at the end of `queue.md`, word for word, and commits
  only that file.
- **It tells the sender once** that it has stopped, and names the new session if
  one is open.
- **It starts nothing:** not the work in the message, and not its loop. The rule
  "start the loop after answering any message" no longer covers a stopped session.
- When the user writes in the stopped window, it answers them as usual.
- Changed: `session-procedures`, `autonomous-loop`, RULES.md. Run `cleanvibe refresh`.

## v2.0.38 (2026-12-24) — task agents are now workers; opening one is not the user being there

From Emma, 2026-12-23: opening a worker's session "is putting them to work", so
it does not mean she is present.

- **The `task` role is now `worker`.** `cleanvibe refresh` renames it in
  `.claude/ROLE`; `task` still works until then.
- **`presence.py`:** in a worker, the opening message never counts as the user
  being in the chat; a message they write after it does. Every other role still
  counts the opening.
- **A worker starts work at once** when its session opens, without waiting for the
  user. It still checks presence first, and at each loop tick.
- Changed skills: `session-procedures`, `autonomous-loop`. Run `cleanvibe refresh`.

## v2.0.37 (2026-12-22) — three roles replace chat mode and work mode; a wiki directory

From Emma, 2026-12-22: "there's managers, task agents, and servants."

- **`.claude/ROLE`** holds `servant`, `task`, `manager` or `undecided`, and
  replaces `.claude/MODE`. The Mode check and Conversation check are gone.
- **New projects start as servants:** no work loop, and the hook blocks its
  ticks. Only the user's instruction changes the role; silence never does.
- **A task agent** runs the loop and stops itself when its job is done. **A
  manager** keeps its loop. Idle servants and managers are not closed.
- **Older projects** become `undecided` at the update: they ask the user for an
  hour, then become task agents. One in conversation mode becomes a servant,
  and a PC manager (`config/logon-projects.txt`) a manager.
- **Chasing** is defined: the session messages the PC manager, which messages
  the one session the user is talking to.
- **`wiki/`** in every new project: what the project knows, one page per thing
  with its sources, apart from its output. Older projects keep their layout.
- Changed skills: `session-procedures`, `autonomous-loop`, `research-practice`. Run
  `cleanvibe refresh` rather than copying them by hand.

## v2.0.26 (2026-12-04) — scripts carry the contact address the user chose

From Emma, 2026-12-04: the address she chose should be in User-Agents. The
old rule ("name themselves generically", never the user's email) had
sessions strip her address to get past a built-in privacy plugin's
refusals.

- **`cleanvibe config contact_email ADDRESS`:** the address scripts put in
  their User-Agent when they call outside services.
- **RULES.md:** scripts carry that address; never strip it to get past a
  privacy check (read such files with the Grep and Read tools). With none
  set, a generic `<project>-<purpose>/1.0`.

## v2.0.25 (2026-12-04) — where the user is comes first; notes keep only firm things

From Emma, 2026-12-04: "Pretty much every single session, by the way, is
supposed to check my whereabouts as its first thing that it does", and the
notes are for firm things: actively consumed items "having them in the
notes is counterproductive".

- **`cleanvibe config location_log PATH`:** a machine-wide home/away log.
  `presence.py` reads the project's `location_log` first, then this one, so
  every project on the machine knows whether the user is home (before, only
  projects whose `.cleanvibe.json` named a log did).
- **RULES.md:** run `presence.py` as the first action of every session and
  every loop tick and say what it shows. New rule: notes keep only firm
  things (decisions, how things work, where things are); tasks and what
  waits on the user live only in `queue.md` and the needs file, and their
  status is checked live before it is reported.
- **Resume prompt:** starts with `presence.py`, and asks for a live check of
  anything waiting before it is reported.
- **`session-procedures`, `autonomous-loop`:** `handoff.md` points to the
  queue and the needs file instead of copying what waits there.

## v2.0.24 (2026-12-04) — queue.md holds only the items; Python 3.9 fix

- **`queue-driven-workflow`:** a new rule, from Emma (2026-12-04): `queue.md`
  contains only the items themselves. No instructions on how to use the
  file, no headings or notes about where items came from or who said what,
  no done-lines: when the work is done, the file is literally empty. How to
  use it lives in the skill and CLAUDE.md.
- **`.claude/scripts/permission_denials.py`:** no longer uses
  `Path.write_text(newline=)`, which needs Python 3.10, so `--open` works on
  Python 3.9 again.

## v2.0.23 (2026-12-03) — the hour rule leaves the template

From Emma, 2026-12-03 (in inochi-no-michikyo): "The graceful stop after an
hour thing is only supposed to be for this repository [...] It was somehow
added to the autonomous loop skill when it's exclusive to this repository."
It now lives only in inochi-no-michikyo's own CLAUDE.md.

- **`autonomous-loop`:** under "There is no such thing as a blocked queue
  item", an item that needs information only the user has is recorded with
  `needs-user` and pressed for (in this chat if they are engaged, otherwise
  through the session that coordinates); the item stays first. The "for up
  to an hour, then stop gracefully" part is gone, and so is the hour-rule
  exception under "Keep it running": only the user stops the cron.
- **`needs-user`:** "Then keep working" no longer points at the hour rule.
- **RULES.md:** "Keep going without asking" says "Press for it
  (`autonomous-loop`)".

Replace both skill files whole with the shipped versions, and RULES.md with
`cleanvibe refresh` (or by hand: drop "the hour rule in " from that line).
If this project's own CLAUDE.md has an hour rule of its own, keep it: that
is the project's rule, not the template's.

---

## v2.0.22 (2026-12-02) — conversation mode: the loop does not fire in a conversation

From Emma, 2026-12-02: everything starts in conversation mode, a project can
turn back into conversation mode, and in conversation mode the work loop must
not even fire (until now the latest reply in a chat was always a tick report).

- **`.claude/MODE`** (new file): `conversation` or `work`. New projects start
  with `conversation`; `cleanvibe refresh` gives an existing project without
  one `work`, and never changes one that exists.
- **`intent_staleness.py` hook:** while MODE says `conversation`, every
  `[cleanvibe cron]` prompt is blocked before the model sees it, except the
  Thirty-minute intake, the Mode check and the new Conversation check. The
  cron can stay registered.
- **session-procedures:** new sections "The mode file" (the user's word
  switches it; the Mode check may move conversation to work, never back) and
  "Conversation check" (two hours after the flag is raised: still a
  conversation, re-arm; otherwise write `work` and start the loop). Starting
  work mode writes `work` first.
- **RULES.md** ("Chat mode, then work mode") and the reopen prompt read MODE.

## v2.0.21 (2026-12-02) — a workflow-file edit needs a yes to that exact change

- **RULES.md, "Outward actions need the user's yes in this chat":** a yes in chat
  clears a workflow run, but an edit to a workflow file (a new schedule) needs a
  yes to that exact change, shown in a line or two. Refused even so, the change
  goes in the needs file.

## v2.0.20 (2026-12-02) — generic client names; outward actions need the user's yes in chat

From four permission refusals in one project on 2026-12-02.

- **RULES.md:** scripts that call outside services name themselves generically
  (a User-Agent like `<project>-<purpose>/1.0`), never the user's email, name or
  account.
- **RULES.md:** outward actions (starting a workflow, adding a schedule,
  deploying) need the user's yes in this chat. Ask in one line with the exact
  command and run it right after the yes; when they're away, put the command in
  the needs file; never reach it another way.

## v2.0.19 (2026-11-30) — engagement states, no blocked queue items, terms name real things

From Emma's 2026-11-29 notes: "the worst failure mode ... is when an agent is too
insistent on doing the work and not insistent enough on getting information from
the person."

- **RULES.md, "Their presence comes first":** attention has two sides, **engaged**
  (in the chat with this agent) and **able to authenticate** (home, at the
  machine). In flow: listen, no permission prompts. Engaged but not in flow: the
  time to ask. **"Move on" means the next item for discussion.**
- **RULES.md:** "Keep going without asking, but get what only they know" (make
  judgement calls; press for information only the user has). New: **a newer word
  replaces the older rule**, never sits beside it. New: **the user's repeated
  terms name real things** (find what they name; `docs/terms.md`).
- **`autonomous-loop`:** there is no such thing as a blocked queue item. The **hour
  rule**: ask for up to an hour (here if engaged, else through the coordinating
  session), then the item stays first, start any end-of-session job unwatched,
  and stop gracefully.
- **`needs-user`:** a need no longer lets you skip the item.
- **`queue-driven-workflow`:** `queue.md` holds only work the agent can drain;
  the user's tasks go in the needs file, stopped, someday and dated work in
  `todo.md`. The done-check names the term's real thing.
- **Scripts:** `presence.py` counts a message typed in the same turn as queued
  cron prompts; `permission_denials.py` counts a retry inside a later chain.

## v2.0.18 (2026-11-28) — `presence.py`: is the user home, and in the chat?

New shipped script `.claude/scripts/presence.py` (Emma, 2026-11-28: "It's
about managing the resources of my presence or absence"). One line: home or
away since when (from a `location_log` named in `.cleanvibe.json`, lines of
`<ISO time> home-enter|home-exit`), and whether the user is in the chat (an
own message in the last 30 minutes, cron prompts and relayed messages not
counted).

**New rule, "Their presence comes first"** (RULES.md): in the chat, only talk
with the user (no write-ups, lookups their question doesn't need, commits or
queue work); record what they said at the first tick after 30 quiet minutes.
When home, put what needs them at the computer in front of them. **The loop
prompt now starts with `presence.py`** and does nothing but say so in one line
while the user is in the chat (refresh your cron prompt from
`autonomous-loop`). **Needs records say what they need:** `needs.py add
--needs body|attention` is required (body: at the computer or somewhere
physical; attention: an answer from anywhere; unsure means attention).

---

## v2.0.17 (2026-11-28) — RULES.md cut to the everyday rules; new `session-procedures` skill

**RULES.md shrunk from 19,826 to about 7,400 bytes.** Emma, 2026-11-27: she hits
her usage limit early, and RULES.md is imported by every project's CLAUDE.md, so
it is sent on every call of every session. Every rule stays, in short form. The
step-by-step procedures used only at set moments (starting work mode, the
Thirty-minute intake, the Mode check, the graceful stop) moved into a new skill,
**`session-procedures`**, read only when one of them comes up. The intake and
Mode check cron prompts now name that skill. `cleanvibe refresh --migrate` still
recognizes the retired headings in a pre-split CLAUDE.md.

Also in this release: the refusal log (`PERMISSION-DENIALS.md`, refreshed by the
Stop hook) and the rule that a refused command is not a finished step.

---

## v2.0.16 (2026-11-25) — Emma's graceful stop; handoff.md; loops survive messages; stopped sessions stay quiet

**RULES.md and `autonomous-loop` revised: the graceful stop, as Emma
defined it on 2026-11-25.** In order: delete all crons; finish the current
task; if a long-running script is still going, keep one 30-minute cron that
only checks whether it is done, and be there when it ends to save its data,
commit and push; write `handoff.md` at the repo root; commit and push; then
reply once and stay quiet. The stop also wants the session compacted, so
that Claude Code's idle compaction has nothing left to do, but an agent
cannot run `/compact` itself, so `handoff.md` carries the state, and the
PC manager closes a stopped window before idle compaction fires.

**Graceful stop, last step:** if a PC manager asked for the stop, the last
act is one message to it, `stop finished: <project folder name>`, so it can
close the window before idle compaction fires (Emma approved, 2026-11-25).

**New rule: search before you say you don't know something about the
user.** Check the places their global instructions name, their other
projects, then open browser accounts, before telling them a fact is missing
or recording it as a need. On 2026-11-25 a session said it didn't have
Emma's phone number, which sat in another of her projects about 300 times.

**New rule: read `handoff.md` when earlier work comes up.**

**`cleanvibe new` warns about a CLAUDE.md above the new folder.** Claude
Code loads it into every session there, and a parent's import from outside
the folder held two unattended first sessions at "Allow external CLAUDE.md
file imports?" for 90 minutes on 2026-11-25.

**New rule: work runs with the work loop on.** A session that starts work
(on any message, or on its own) first checks `CronList` and starts the loop
if it is missing; the same after answering a message. On 2026-11-25 many
sessions started work without their loops, and the loop is what keeps a
transcript saved properly.

Why: since about 2026-10-30 Claude Code compacts idle sessions about 55
minutes into a quiet spell ("Compacted while idle, before the prompt cache
expired"; off with `"idleCompaction": false` in settings.json). It spends
usage, replaces the history with a summary, and writes a transcript entry
that looks like activity. CleanVibe's work loop, graceful stop and
idle-close all assumed an idle session does nothing, so on 2026-11-25 none
of 14 gracefully stopped sessions ever read as idle or closed.


**RULES.md revised:** after a graceful stop the session sends its stop reply
once and then stays quiet. A new rule, **Don't message stopped sessions, and
never message every session**: a stopped session gets no further messages
unless the user asks, and no session sends one message to every session.

**`autonomous-loop` revised:** the same, in its graceful-stop paragraph.

Why: on 2026-11-25 pc-manager stopped 14 sessions gracefully, to close each
once idle (an hour with no message). Their stop replies, relays and one
check-in sent to every session kept restarting their idle clocks, so none
closed and the machine stayed crowded. Where "done" is detected by idleness,
messages keep finished sessions alive, and a broadcast is the worst case.

---

## v2.0.15 (2026-11-25) — graceful stops handle running jobs; the shipped text quotes no one

**RULES.md and `autonomous-loop` revised: a graceful stop deals with jobs
still running.** Before going quiet, every process or detached job the
session started that is still running gets one of two things: wait for it
and do its follow-up (score, clean up, commit), or leave one armed one-shot
`CronCreate` check, timed for its expected finish, that does the follow-up.
A devlog note does not count. The stop reply lists those jobs next to the
deleted cron ids. Why: on 2026-11-25 a project stopped gracefully while a
detached GPU run was at 127 of 480 rows, and nothing watched, restarted or
scored it until Emma noticed at 17:00.

**RULES.md, `autonomous-loop`, `queue-driven-workflow`, `needs-user` and the
hook revised: the dated quotes are gone from the shipped text.** The rules
are stated in general terms; the history behind them stays on this page and
in the devlog. Emma decided this on 2026-11-25. The quotes, for the record:
- The loop keeps going after one item (v2.0.6, 2026-10-17): "why does it do
  it once an hour lol" and "Change the loop rule".
- Only the first item (2026-10-15): "You have to tell it to only do the
  first item and then remove it."
- Actionable idle ticks (2026-11-20): send "an actual meaningful message
  saying what it is that needs to be done, so there's something actionable."
- A long queue is healthy (2026-11-20), after a session rushed a long queue
  in inochi-no-michikyo.
- Private repos and Actions minutes (2026-11-21): "no private repos should
  burn actions minutes unless configured to do so"; on 2026-11-23 a research
  project added CI to a private repo and spent her minutes.
- Needs records (2026-11-20): cleanvibe "just asks and it just waits", and
  "I oftentimes don't actually know what's waiting on me."
- Reports (2026-11-20): it is better for the PC manager "to be given like
  reports", after a job search signed her up for work needing a first-aid
  certificate and sign-ups hung for hours unnoticed.
- "Pin this" (2026-11-20).

---

## v2.0.14 (2026-11-23) — private repos have GitHub Actions turned off in code

**Hook `.claude/hooks/intent_staleness.py` revised:** on every prompt (at most
once an hour per project) it checks the project's GitHub remote; if the repo
is private and Actions is on, it turns Actions off for that repo and tells the
agent to delete the workflow and log it. Allowed only by `cleanvibe config
actions_on_private true` or `"actions_on_private": true` in `.cleanvibe.json`.
Why: on 2026-11-23 a research project that never loaded
`queue-driven-workflow` added CI to its private repo and spent Emma's minutes.

**RULES.md revised:** the practices line now says "CI only on a public repo",
and a new rule, **No GitHub Actions on private repos**, holds whatever skill
is loaded.

**`cleanvibe_upgrade.py` revised:** retries the install while pip's index
catches up with PyPI.

---

## v2.0.13 (2026-11-22) — private repos spend no GitHub Actions minutes

**New command `cleanvibe config`** holds settings for every project on the
machine, in `~/.cleanvibe/config.json`. The first is `actions_on_private`,
off by default.

**Skill `queue-driven-workflow` revised (Testing):** a public repo gets a
simple CI workflow; a **private** repo gets none unless
`cleanvibe config actions_on_private` prints `true`, and runs its full test
suite locally before every push. If a private repo already has a workflow
that runs tests on push or pull request and the setting is off, delete it
and log it; ask before touching any other workflow. Why: Emma's Actions
minutes ran out on 2026-11-21 ("no private repos should burn actions
minutes unless configured to do so").

**Replication `pages.yml`:** the build job now skips pushes to a private
repo unless `CLEANVIBE_PAGES` is `true`; a run started by hand still builds.

---

## v2.0.12 (2026-11-21) — new releases are picked up by themselves

**New script `.claude/scripts/cleanvibe_upgrade.py`** (existing repos: `cleanvibe refresh`, which
writes it). It checks PyPI and, when a newer cleanvibe is out, upgrades the installed one (one
session at a time, under a lock in `~/.cleanvibe/`) and runs `cleanvibe refresh` on the project.
`--check` only says what it would do.

**Needs records gain a third kind, `report`** (`needs.py add --kind report`; the `needs-user`
skill says when). It is odd behaviour the user should hear about even though nothing waits on them:
a session did something they didn't ask for, a step hung or kept failing for hours, or a session
gave up. Why: Emma, 2026-11-20, the PC manager is better "given like reports", after a job search
signed her up for work needing a certificate she doesn't have and sign-ups hung unnoticed.

**The loop-tick hook says when a release is out** (`.claude/hooks/intent_staleness.py`). It asks
PyPI at most every 6 hours per machine and prints nothing on any problem.
`cleanvibe-update-check` says to run the script that tick, without waiting for the weekly check.
Why: Emma, 2026-11-20, "whenever there's a new release ... there's always going to be an update";
until now releases reached projects only at the weekly check, and her installed cleanvibe sat on an
old version for nine hours.

## v2.0.11 (2026-11-21) — "pin this"; actionable idle ticks; "is it still worth it?"; private unless told public

**`autonomous-loop` step 3** (existing repos: `cleanvibe refresh`):
- An idle tick's message must be actionable: what is waiting and the one
  thing the user could do or decide. Never a bare "nothing changed".
- Before refilling the queue, if the user hasn't written about the project for
  7 days or more, record one needs decision: "Is <project> still worth working
  on?" (default: keep going).

Why: hours of empty ticks gave Emma nothing to act on, and work had gone on
"well past the point that it was useful" (Sutra).

**Shipped rules (`RULES.md`): "Pin this" means it matters** (existing repos: `cleanvibe refresh`).
When the user says "pin this" or "put a pin on this", the session writes what was pinned into
`INTENT.md` at once, as a constraint in their words, with the date. Why: offhand phrasing and
important instructions look alike in chat, and Emma uses the pin to mark which is which.

**Publishing: a repo is private unless the user says public** (existing repos: `cleanvibe refresh`).
The default rule in a new CLAUDE.md now creates a private repo and goes public only on the user's own
word; a guess from the material, the name or the project's purpose no longer counts. `cleanvibe
refresh` (and `--migrate`) replace the old "Visibility follows any signal" wording, word for word,
and leave a Publishing section the user chose or edited alone. Why: the old rule made repos public
that should not have been (2026-11-18), and the user's correction was "a repo is private unless
she says it is public".

## v2.0.10 (2026-11-20) — the needs file: work only the user can do; pull with `--rebase=merges`

**New skill `needs-user` and script `.claude/scripts/needs.py`** (existing repos: run
`cleanvibe refresh`, which writes both). A step that only the user can do (a login, a payment, a
signature, a risky yes) is recorded in `NEEDS-USER.md` at the project root (name configurable as
`needs_file` in `.cleanvibe.json`), one record each with what to do, what it blocks, where they have
to be, and a status. Sessions record these when they plan the queue, not when they reach the step,
and never just write "waiting" and stop. The shipped rules (`RULES.md`) say so too. A PC manager
reads every project's needs file and pushes the user until each is done. Why: Emma, 2026-11-20,
"I oftentimes don't actually know what's waiting on me"; cleanvibe "just asks and it just waits".

**`cleanvibe refresh` fix:** a CLAUDE.md that only *mentions* the RULES.md import in prose is no
longer treated as importing it (cleanvibe's own CLAUDE.md does; refresh had written a RULES.md
there). Refresh and `--migrate` now look for the import line itself, as doctor does.

**`autonomous-loop`: "Pull before you push" now says `git pull --rebase=merges`** (existing repos:
`cleanvibe refresh`, or copy the skill from a fresh project). The 2.0.9 text said plain
`git pull --rebase`, which flattens merge commits. On 2026-11-20, in cleanvibe-commercial, it took
apart an unpushed `git subtree add` and replayed the merged repo's own history at the top level,
with conflicts in every shared file. `git rebase --abort` restored it. Projects with any merge commit
are affected.

## v2.0.9 (2026-11-20) — shipped rules in RULES.md, `cleanvibe refresh`; a long queue is healthy; bare-prompt runs go to the GitHub folder

**`autonomous-loop` and `queue-driven-workflow`: one new bullet each (copy them from a fresh
project).** `autonomous-loop`, under "The work keeps the project's normal standards": *A long
queue is healthy, never a reason to rush.* Do each item to the same standard whether the queue
holds three items or eighty; never shortcut, skip or batch-close items to make it shorter.
`queue-driven-workflow`, under "Queue and longer-horizon work", says the same. Why: a session in
inochi-no-michikyo rushed a long queue; Emma asked for agents to be told outright (2026-11-20).

**`autonomous-loop`: a second new bullet in the same section (copy it from a fresh project).**
*Settle permissions before the loop, not inside it:* try each kind of action the queue needs once
before arming the cron, so prompts come up while the user is there; a step refused during the loop
(permission prompt or auto-mode classifier) is recorded as a BLOCKED-ON-USER-ACTION blocker naming
the refused action, never worked around, and the loop carries on with what doesn't depend on it.
From the cleanvibe-commercial founding brief (2026-11-20).

**`autonomous-loop`: step 1 ("Commit and push") gains "Pull before you push"** (copy it from a fresh
project): after committing, `git pull --rebase`, then push; on a conflict, `git rebase --abort`,
record a blocker and keep working locally; never force-push. Why: an edit the user makes on GitHub
(from their phone) otherwise gets every later push rejected.

**CLAUDE.md template (v2): the "AskUserQuestion only when the user is clearly here" bullet ends
with a new sentence** (existing repos: add it by hand): *Keep every question short: one decision
per question, a sentence or two, and say what you will do by default if there is no answer.*

**New projects: the shipped rules move to `.claude/cleanvibe/RULES.md`** (existing repos: no
change yet; a migration comes later). A new project's `CLAUDE.md` now holds only its own text:
setup, Publishing, a *Repository name* section, an empty *This project's own rules* section, the
import line `@.claude/cleanvibe/RULES.md`, and the update-check date under `## Skills`. Everything
cleanvibe ships ("How this project works" through "Files", the skills prose, the behavior rules) is
in `RULES.md`, identical for every project, so an update can replace it whole instead of asking
for a hand merge. `cleanvibe doctor` has a new `rules` check: if CLAUDE.md imports RULES.md, it
must exist and match. The first and resume prompts and the intake/Mode-check cron prompts now
point at "the project rules". Why: CLAUDE.md mixed shipped rules with each project's own text, so
every rule change needed "existing repos: add it by hand" (cleanvibe-commercial,
`docs/data-vs-code-in-cleanvibe.md`). The import was verified with `claude -p` before the split.

**New command `cleanvibe refresh [PATH] [--dry-run]`, and `cleanvibe-update-check` gains a step 0
that runs it** (existing repos: copy the skill from a fresh project, or let `cleanvibe refresh`
do it). Refresh rewrites what cleanvibe ships from the installed version: every skill, `RULES.md`
(only when CLAUDE.md imports it), the hooks and the intake script. It adds cleanvibe's hook
entries to `.claude/settings.json` and leaves every other entry alone, and it respects
`"session_log": false`. It never touches CLAUDE.md, INTENT.md or any other project file.
**`cleanvibe refresh --migrate`** moves an existing project to the split once:
- Rule sections leave CLAUDE.md, and RULES.md is written.
- The project's own sections, and the update-check date, stay.
- The old file is kept at `.claude/cleanvibe/CLAUDE.pre-split.md`.
- Any rule section that was edited locally is printed as CHECK. It is
  recognized against the 2.0.8 wording, so an untouched project prints
  nothing.

Why:
updates had been made by copying text from this page by hand, and that kept going wrong.

**Resume prompt (no change to existing repos; new sessions get it from the installed cleanvibe):**
a reopened project now runs `git status` first and treats uncommitted changes as work an
interrupted session left on the first queue item: finish it or commit what is good, never discard.

**CLI (no change to existing repos):** `cleanvibe` and `cleanvibe new [NAME]` run from a drive
root, the home folder or the Windows system folder now create the project under
`~/Documents/GitHub` (or `$CLEANVIBE_PROJECTS_DIR`) if it exists, and say so.

## v2.0.8 (2026-11-13) — emergency: `--no-claude` removed; graceful stop; data lake as staging

**`--no-claude` is gone from every command** (no change to existing repos). A project created
without launching never got its first-session prompt, so its intake and work mode never started.
Emma: "once you open something up with no Claude, it ceases to be a functional project." Every
command now launches its session; passing `--no-claude` is an error. (`replicate --batch` still
scaffolds without launching, so a batch doesn't open one window per paper.)


**`autonomous-loop`: new bullet under "Keep it running" (copy it from a fresh project).** A graceful
stop ends one window only: delete the cron, go quiet so the window can be closed; the next session
starts the loop again. It is never a standing order and never goes into `INTENT.md` or the queue as
one. **CLAUDE.md template (v2): new rule after "Stop" and "don't"** saying the same (existing repos:
add it by hand). Why: on 2026-11-10 a session recorded a graceful stop as "resume only on Emma's
say-so" in its INTENT.md. Emma: "The only purpose of a graceful stop is to stop that specific
window ... It is not intended as stopping any work from happening at all."

**CLAUDE.md template (v2): "The data lake" gains a paragraph** (existing repos: add it by hand).
`data_lake/` is a staging area: once material is dealt with, `git mv` it out to where it belongs and
commit; move, never delete; what is left is unfinished intake. Emma: "almost everything is supposed to
be moved out of the data lake once it is done there."

## v2.0.7 (2026-10-30) — new skill: `browser-persistence`

**New skill `browser-persistence` (existing repos: copy `.claude/skills/browser-persistence/SKILL.md`
from a fresh project, and add `browser-persistence` to the skill list and the "Web pages" line in
CLAUDE.md's `## Skills` section).** Sessions using Claude in Chrome gave up early and closed tabs the
user still needed (case study 10, 18 transcripts): they skipped sites without opening them, quit on a
first "Permission denied" that worked 45 minutes later, waited a week for the user to download files
Chrome could have fetched, and closed a CAPTCHA or login tab in the same turn they handed it over.
Claude Code's general browser guidance says to stop and ask after 2-3 failing attempts; with the user
away, that leaves the task sitting. The skill: open the page in Chrome before giving up on curl; read
"2-3 attempts" as identical attempts and try different approaches first; treat a first error as
retryable; don't skip a site unseen; scroll to the end before concluding; hand a step over by leaving
its tab open and saying which window it is in; close only finished tabs; still never solve bot checks,
buy things, create accounts or enter card or ID data.

**Relaunch restarts the work loop (existing repos: add to the prompt in `!runClaude.bat`, after the
Mode check sentence: "If work mode has started, start the work loop now with the autonomous-loop
skill, before anything else: crons end with the session that made them, so a relaunch has none.").**
Crons last only as long as the session that made them, and the resume prompt never said to start the
loop again, so every relaunch of a project in work mode came back without one.

**A name you chose is the repo name (existing repos: in CLAUDE.md, replace the descriptive-name
`gh repo create` and work-mode step 3 with the folder name, if you chose it).** Sessions replaced names
the user gave with longer "descriptive" ones. cleanvibe now writes one of two CLAUDE.md texts at
creation: a chosen name is kept as the repo name; only a generated passphrase gets a descriptive one.

---

## v2.0.6 (2026-10-17) — the loop keeps going after the first item

**`autonomous-loop` (existing repos: copy the text from a fresh project).** The tick
still works only the FIRST item, never reading down the queue for one it can do,
but no longer stops after it: once the first item is done and deleted, the next item
is the new first item, and the tick works it the same way, one at a time, until the
queue is empty or about 25 minutes have passed. The cron prompt changes from "on its
own, and only that item" to "on its own ... Then the next item is the new first item
... until the queue is empty or about 25 minutes have passed". Why: one item per
half-hour tick left 29 minutes idle; a queue of 81 one-minute checks would have taken
about 40 hours. A running cron keeps its old prompt until it is created again.

---

## v2.0.5 (2026-10-15) — the loop works the first queue item only

**`autonomous-loop` (existing repos: copy the text from a fresh project).**
The tick no longer takes "the top item in `queue.md` you can do ... then the
next". Told that, agents read the whole queue, sorted it into what they could
and could not do, and raced through it: on 2026-10-15 one session closed about
forty items overnight, most by parking the hard part at the end of the queue,
and then six items in twelve minutes, shipping work it knew was wrong. Emma:
"You have to tell it to only do the first item and then remove it."

The tick prompt is now "Commit and push any and all changes. Then work the
FIRST item in queue.md, on its own, and only that item: do it, delete it from
queue.md, and log it in devlog.md in the same commit. Do not look past the
first item for another one; if it is stuck on a question, make the call
yourself and record why. If the queue is empty, refill it from the open
questions. Re-read INTENT.md and update it if your understanding has changed;
fill in README.md if the purpose is now clear. Check the clock before writing
any time down." Step 2 says the same, and step 3 no longer sorts `todo.md`
items by whether they are "blocked". **A session running the 2.0.4 cron should
delete it and create one with the new prompt.**

## v2.0.4 (2026-10-04) — INTENT.md staleness arrives on each tick

From the ai-context-research Claw4S note: duties whose cue arrives in the
agent's context were kept; duties it had to notice lapsed, and naming
INTENT.md in the tick prompt did not keep it current. So the staleness
itself now arrives.

**New hook (cleanvibe 2 projects; existing repos: copy both files from a
fresh project).** `.claude/hooks/intent_staleness.py` runs on
`UserPromptSubmit`; on a prompt that starts with `[cleanvibe cron]` it adds
"INTENT.md last changed H hours and N commits ago" to the agent's context,
and prints nothing otherwise. `.claude/settings.json` gains the
`UserPromptSubmit` entry. No skill text changed.

## v2.0.3 (2026-09-29) — name the standing duties; make the parts agree

From the ai-context-research study of cleanvibe's own transcripts (case study
06): loop ticks did exactly what the tick prompt named and skipped standing
duties it didn't name.

**`autonomous-loop` (existing repos: copy the text from a fresh project).**
The tick prompt is now "commit and push any and all changes, then continue
working on the queue (refill it from the open questions if it is empty).
Re-read INTENT.md and update it if your understanding has changed; fill in
README.md if the purpose is now clear. Check the clock before writing any
time down." A new step 4 says to keep the standing files current, and
"blocked" no longer counts as "nothing to do". If a session is running the
2.0.2 cron, delete it and create one with the new prompt.

**`research-practice`.** Downloads the agent fetches go in
`data_lake/downloads/`, kept apart from the user's material.

**`cleanvibe-update-check`.** A new step checks that the skills and CLAUDE.md
agree, and says CLAUDE.md wins when they conflict.

cleanvibe 2 projects also get new `CLAUDE.md` rules (copy them from a fresh
project):
- Times come from the clock (`date`), never from estimates or schedules.
- Before recording the user's stance, quote them; ask if the input was
  dictated or ambiguous.
- Claude Code's memory directory is outside the project; project memory goes
  in INTENT.md.
- Constraints the user gives in chat go in INTENT.md, so they survive
  compaction.
- Edit prose with the file tools, chain dependent shell steps, and confirm an
  edit landed before logging it.

The session-log hook now renders `[cleanvibe cron]` prompts under
`## Cron`, and the first and resume prompts name the update check.

**Chat mode first (2026-10-01).** A session now starts in chat mode: the chat
is the project from the first message, and the agent stays light and
conversational (no file edits, commits, plans or option menus) until the user
says to start working or an hour passes without a message from them. The
intake script reports how long ago the user's last message was and returns
CHAT MODE (with the time of the next Mode check) or WORK MODE; it can be
re-run as the Mode check. Starting work mode writes INTENT.md, creates a
**private GitHub repository under a descriptive name** (not the folder name)
and pushes, fills in the README, plans, and starts the loop. The old
"substantial engagement, start in 60 minutes" verdict is gone. The
`autonomous-loop` skill now says the work-mode switch decides when the loop
starts. Existing repos: copy CLAUDE.md's "Chat mode, then work mode" and
"Mode check" sections and the new `.claude/scripts/data_lake_intake.py` from
a fresh project.

---

## v2.0.2 (2026-09-27) — one simple work loop; the chat-test proposals

**`autonomous-loop` is replaced (existing repos: copy the text below).** One
cron every half hour (`7,37 * * * *`) with the prompt "commit and push any and
all changes, then continue working on the queue". No separate flush or status
crons. An empty research queue refills from `research/SUMMARY.md` before
idling. If a session is running the old three crons, delete them and create
this one.

cleanvibe 2 projects also get six clarifications in `CLAUDE.md` (from case
study 04): "nothing to go on" means the user has said nothing at all; no
strict instructions is not no work (research the subject); if the user says
the tool or chat is the subject, it is; the intake says the user is "present",
not "steering"; ask one short question when a present user's worry could
point either way.

`.claude/skills/autonomous-loop/SKILL.md`, full text:

````markdown
---
name: autonomous-loop
description: Use when the user wants a long stretch of autonomous work (hours, overnight, or while they are away) — set up one local cron that every half hour commits and pushes everything and keeps working the queue. Also use when deciding whether that cron should keep running.
---

# Autonomous loop — one cron, every half hour

When the user wants you to keep working on your own for a long stretch (hours,
overnight, while they are away), set up **one** local `CronCreate` job:

- **Schedule:** `7,37 * * * *` (every half hour, off the busy :00/:30 marks),
  recurring.
- **Prompt:** `[cleanvibe cron] Commit and push any and all changes, then
  continue working on the queue.`

That's the whole loop. Each time it fires:

1. **Commit and push** everything that has changed, with messages that say what
   and why. Push only if the repo has a remote. No empty commits.
2. **Continue working on the queue.** Take the top item in `queue.md` you can
   do and do it, then the next, for as long as it makes sense. Delete finished
   items from `queue.md` and log them in `devlog.md` in the same commit.
3. **When the queue runs dry, refill it before idling.** In a research project,
   take the top open question in `research/SUMMARY.md`, plan it into
   `queue.md`, and work it. Otherwise take the next `todo.md` item that is
   unblocked, bounded and checkable. If there is truly nothing, the tick is
   **idle**: say so in one line. An idle tick is normal, not a problem to solve.

The job is session-local (`durable: false`): it fires only while this session
runs, so a later session sets it up again if the user still wants autonomous
work.

## The work keeps the project's normal standards
- Claim something works only after running it. Never weaken, skip or delete a
  test to get green; record the defect instead.
- If you don't understand something well enough to do it, write the question
  down (a queue item, or `INTENT.md`) instead of guessing.

These are how the work is done, not reasons to stop the loop.

## Keep it running
- **Do not turn the cron off yourself.** Not because the queue is empty, not
  because a tick failed, not because something looks risky, and not at the
  end of a burst of work. Only the user stops it (directly, or through the
  `emergency-stop` skill).
- If something goes wrong, say so plainly in your next message and carry on
  with whatever is still safe to do.
- In a cleanvibe project, the thirty-minute intake in CLAUDE.md decides when
  the loop starts. Elsewhere, start it when the user asks for autonomous work.

**Why one cron:** earlier versions ran separate hourly work, flush and status
crons. In practice the flushes and status reports weren't useful, and one
item per hour left long idle stretches (case study 05). One half-hourly
"commit, push, keep going" does the work with less ceremony.

Replication projects (`cleanvibe replicate`) are bounded jobs and do not use
the loop.
````

---

## v2.0.0 (2026-09-26) — cleanvibe 2: low-information sessions; skill revisions

cleanvibe 2 changes how new projects start (see the README). For **existing
repos**, what matters here is three skills:

- **`autonomous-loop` — rewritten.** The same three staggered crons (work
  `:03`, flush `:15`, status `:42`) and the same standards, without the
  start / kill-on-refill / restart choreography and the pinned tail items.
  Agents read those as licence to switch the loop off. Now only the user stops
  the crons; an idle tick is normal. If your `queue.md` still has an
  "Always last — restart the cron" section, you can delete it.
- **`research-practice` — new.** Research on any topic (not only CS papers):
  pin the question down (ask only if the user is present; otherwise infer and
  record the assumption), survey wide then deep, `research/SUMMARY.md` as a
  living answer with confidence, `research/sources.md`, claims tied to sources.
- **`queue-driven-workflow` — revised.** Framed as the development practice;
  in a cleanvibe 2 project it creates `queue.md`/`todo.md`/`devlog.md` when the
  work turns into a build; CI once the project has a remote.

Also: AskUserQuestion is for when the user is clearly present and replying;
otherwise decide and write the assumption down. Add `research-practice` to the
skill list in your `CLAUDE.md` `## Skills` section.

`.claude/skills/autonomous-loop/SKILL.md`, full text:

````markdown
---
name: autonomous-loop
description: Use when the user wants a long stretch of autonomous work (hours, overnight, or while they are away) — set up three local hourly crons (work, flush, status) that keep the work moving, committed and readable. Also use when deciding whether those crons should keep running.
---

# Autonomous loop — three hourly crons

When the user wants you to keep working on your own for a long stretch (hours,
overnight, while they are away), set up three local `CronCreate` jobs. They are
session-local (`durable: false`): they fire only while this session runs and end
with it, so a later session sets them up again if the user still wants
autonomous work. Stagger the minutes so the ticks don't collide:

1. **Work, `3 * * * *`.** Each tick:
   - **Sync.** `git fetch`, then fast-forward or rebase. Never force-push, never
     `reset --hard`, never discard work from another machine or session.
   - **Work.** Take the top item in `queue.md` that you can do, and do it. If
     nothing in the queue is doable, take the next `todo.md` item that is
     unblocked, bounded and checkable, plan it into `queue.md`, then do it.
     If there is still nothing, the tick is **idle**: say so in one line and
     stop there. An idle tick is normal, not a problem to solve.
   - **Commit and push**, deleting finished items from `queue.md` and logging
     them in `devlog.md` in the same commit.
   - **Report** in one line: the commits, or `idle: <reason>`.
2. **Flush, `15 * * * *`.** Commit and push anything left uncommitted. No empty
   commits. (Session transcripts are committed by the session-log hook, not by
   this cron.)
3. **Status, `42 * * * *`.** Report only, no changes: what advanced since the
   last report (commits), the queue as it stands, anything blocked (with its
   not-done tag and the specific blocker), and test health.

## The work keeps the project's normal standards
- Claim something works only after running it. Never weaken, skip or delete a
  test to get green; record the defect instead. Check CI, not only local runs.
- If you don't understand something well enough to build it, write the question
  down (a queue item, or `INTENT.md`) instead of guessing.

These are how the work is done, not reasons to stop the loop.

## Keep the crons running
- **Do not turn the crons off yourself.** Not because the queue is empty, not
  because a tick failed, not because something looks risky, and not at the end
  of a burst of work. Only the user stops them (directly, or through the
  `emergency-stop` skill).
- When something goes wrong, the loop is how the user finds out: report it in
  the next status tick and carry on with whatever is still safe to do.
- If the queue is replanned mid-session, leave the crons alone; the next work
  tick picks up the new top item.
- In a cleanvibe project, the thirty-minute intake in CLAUDE.md decides when
  the loop starts. Elsewhere, start it when the user asks for autonomous work.

**Why:** long autonomous stretches usually fail by quietly losing the thread.
The work tick keeps progress steady and committed, the flush makes sure nothing
is lost, and the status tick keeps the thread readable for when the user comes
back.

Replication projects (`cleanvibe replicate`) are bounded jobs and do not use
the loop.
````

`.claude/skills/research-practice/SKILL.md`, full text:

````markdown
---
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
  to a source.
- Downloads and datasets go in `data_lake/`; throwaway fetches go in `scratch/`.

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
````

`.claude/skills/queue-driven-workflow/SKILL.md`, full text:

````markdown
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
- **Mirror `queue.md` into the task tool.** TaskCreate items as you add them to queue.md; mark `in_progress` when starting; `completed` when done. The two views must not drift.
- **Keep CLAUDE.md up to date.** As the project takes shape, record architectural decisions, conventions, and anything needed to work effectively in this repo.
- **Update README.md regularly.** It should always reflect the current state of the project for human readers.

## Queue and longer-horizon work
- **`queue.md`** — what's being worked on right now. Items get deleted on completion; do not leave checkmarks or status indicators behind. If it's not in `queue.md`, it's not in scope for the current session.
- **`todo.md`** — the **long-term horizon** of the project. Multi-session goals, architectural ambitions, future capabilities. Items in `todo.md` are *abstract*: they describe a destination, not a step. When work begins, an item is pulled from `todo.md`, decomposed into concrete executable steps in `queue.md`, mirrored into the task tool, and executed. As `queue.md` drains, refill it from the next `todo.md` item.
- **`devlog.md`** — where **"done" lives**. Every finished queue item is deleted from `queue.md` and appended as a dated entry here, in the same commit as the work. Releases (tag + one-line note) and notable milestones also go here.
- **Flow:** `todo.md` (abstract horizons) → `queue.md` (concrete steps) → task tool (in-flight work) → `devlog.md` + `git log` (history). Items only ever flow forward.
- **When to stop and hand back:** `queue.md` is empty, what is left in `todo.md` is still too abstract to break down, and tests (and CI, if the project has a remote) pass.

## Testing
- **Write unit tests early.** As soon as there is testable logic, create a test file. Use `pytest` for Python projects or the appropriate test framework for the language in use.
- **Set up CI once the project has a GitHub remote.** A `.github/workflows/ci.yml` that runs the test suite on push and pull request. Keep it simple — install dependencies and run tests.
- **Keep tests passing.** Do not commit code that breaks existing tests. If a change requires updating tests, update them in the same commit.
````

---

## v1.18.0 (2026-09-26) — `cleanvibe chat`, private by default, starting prompts

No skill bodies changed; nothing in `.claude/skills/` needs refreshing.

- **New mode `cleanvibe chat`**: a git-tracked conversation about one topic.
  Existing projects are unaffected.
- **Private by default.** Generated queues and CLAUDE.md now create repos with
  `gh repo create --private`, and the Pages workflows skip the deploy on a
  private repo (uploading the report as a workflow artifact). If this repo's
  `pages.yml` was generated by an older cleanvibe and the repo is private, the
  Pages deploy will fail on every push. Copy the `if:` gate from a fresh
  `cleanvibe research` scaffold, or make the repo public.
- **Starting prompt.** New scaffolds launch Claude with a first message
  describing the mode; `!runClaude.bat` carries the same prompt.
- **Dangling section references (fix in existing repos).** Projects generated
  by `new`, `research` or `original` since v1.14.0 have `queue.md` / `todo.md`
  lines like ``See `CLAUDE.md` § "Workflow Rules"``, pointing at CLAUDE.md
  sections that moved into skills. Replace each one with a pointer to the
  skill: "Workflow Rules" and "Queue and longer-horizon work" →
  `queue-driven-workflow`; "Autonomous productivity loop" → `autonomous-loop`.
  `cleanvibe doctor` lists them (check `section-refs`).

---

## v1.15.0 (2026-06-05) — Copyright fix: replication papers are NEVER committed

`cleanvibe replicate` was committing the paper into the generated repo (the
extracted arXiv LaTeX `source/`, the clawRxiv `paper.md`, the downloaded URL
source), which redistributes a copyrighted work. Fixed: the **entire**
`replication_target/` tree is now gitignored (`replication_target/*` +
`!replication_target/.gitkeep`) and the paper is only ever populated **locally**
by `download_paper.py`. clawRxiv and URL modes gained their own
`download_paper.py` (re-fetch from the API / recorded URL); the arXiv scaffolder
still downloads before launch but commits nothing. Authors' code added as a
submodule now needs `git submodule add -f` (gitignored path; only the gitlink is
committed).

**If you have an older replication repo:** check whether the paper text was
committed (`git ls-files replication_target`). If so, replace your `.gitignore`'s
`replication_target/*.pdf`-style lines with `replication_target/*` +
`!replication_target/.gitkeep`, then `git rm -r --cached replication_target`
(keeping `.gitkeep`) and commit — the paper should never have been in history.

(Replication projects are not auto-vendored the skill set, so this is a
template/behavior change rather than a skill update.)

---

## v1.14.0 (2026-05-30) — Workflow behaviors become standalone skills

The reusable workflow prose that used to be inlined into every generated
`CLAUDE.md` is now **six standalone skills**, vendored into each repo's
`.claude/skills/` and installable globally at `~/.claude/skills/`. `CLAUDE.md`
keeps only a short `## Skills` pointer plus project-specific content. Single
source of truth: `cleanvibe/skills.py` (`write_skills()`).

The six skills (slug — trigger):

1. **`emergency-stop`** — repeated "stop" / explicit halt demand → kill all
   running processes, background jobs, and this repo's GitHub Actions runs, then
   take no further actions until "emergency stop ended".
2. **`cron-is-local`** — user says "cron"/"schedule" → the in-session
   `CronCreate` tool, local, standing consent; just set it up.
3. **`autonomous-loop`** — starting extensive/large-scale autonomous work → the
   three-cron playbook (work-loop `3 * * * *`, auto-flush `15 * * * *`,
   status-report `42 * * * *`) with its full lifecycle.
4. **`queue-driven-workflow`** — any multi-step/planning work → plan into
   `queue.md` first; the `todo.md` → `queue.md` → `devlog.md` flow;
   delete-don't-check completion; task-tool mirroring; tests/CI discipline.
5. **`writing-style`** — writing any prose → avoid the self-congratulatory
   "honest"/"frank"/"candid"/"transparent" move; name failures flatly.
6. **`cleanvibe-update-check`** — session start, weekly → fetch this page and
   refresh `.claude/skills/` to the latest shipped versions.

**Migrating from v1.13.x and earlier:** delete the inlined Workflow Rules,
Writing, Cron, three-cron, weekly-update-check, and Emergency Stop sections from
your `CLAUDE.md`; add the six skill files under `.claude/skills/` (copy from a
freshly-scaffolded project or from cleanvibe's `skills.py`); replace the removed
prose with the `## Skills` pointer. The `migrate_repos_to_skills.py` script in
the cleanvibe repo automates exactly this.

---

## v1.11.0 (2026-05-26) — Autonomous productivity loop (three-cron playbook) + this update mechanism

### New section: "Autonomous productivity loop — the three-cron playbook"

Replaces the prior "Hourly status-report cron for extensive work" section
(single cron at the top of the hour) with a generalized **three-cron**
playbook that has shown the strongest empirical productivity in the
maintainer's own large-scale autonomous sessions. The three crons stagger
across the hour and play different roles:

1. **Work-loop cron — `3 * * * *` (hourly at :03)** — the engine. Sync remote
   (never force-push or `reset --hard`), take the top actionable `queue.md`
   item or promote one from `todo.md`, hold the hard rails (never fake,
   never weaken / skip / delete a test, never claim "works" without measuring,
   name unbuilt things plainly, verify CI not just local), commit + push,
   one-line report.
2. **Auto-flush cron — `15 * * * *` (hourly at :15)** — the backstop. Commit +
   push pending work; no empty commits.
3. **Status-report cron — `42 * * * *` (hourly at :42)** — the heartbeat,
   reporting only, no code changes.

**Lifecycle:**

- A fresh session **starts all three crons** as the opening queue item.
- A mid-session large-scale queue **re-fill kills the running crons** as its
  first item.
- Entering planning mode **disables** the crons.
- The last two queue items, always pinned at the tail, **ensure the three
  crons are running** and then **run the status-report independently** as an
  end-of-session summary.

Migrating from v1.10.x: delete the old single-cron section and the
single-cron bootstrap-queue references; add the three-cron section using the
wording in `cleanvibe/templates.py` `claude_md()` and `queue_md()`.

### New section: "Check cleanvibe for skill updates (weekly)"

The section you're reading from. Every generated `CLAUDE.md` carries a small
self-update pointer with three fields:

- *Generated by cleanvibe version:* the version that wrote the file.
- *Last cleanvibe update check:* the date the check last ran. **Weekly** —
  if the last-check date is more than 7 days ago, fetch this page and fold
  in any newer entries.
- *Updates source:* `https://cleanvibe.emmaleonhart.com/updates.md`.

The check is opportunistic: if `WebFetch` fails (offline, DNS, page down),
leave the date alone and try next session.

---

## v1.10.0 (earlier) — Bootstrap queue actually starts the cron

The bootstrap queue's opening step actually creates the local cron rather
than only describing the kill/restart lifecycle. (Now generalized to the
three-cron playbook in v1.11.0.)

## v1.9.0 (earlier) — Hourly status-report cron pinned in tail

`## Always last` section pinned at the tail of every generated `queue.md`,
restarting the hourly status cron and running a final status report.
(Generalized to ensure all three crons in v1.11.0.)

## v1.8.0 (earlier) — Cron jobs and scheduled work LOCAL by default

"Cron requests are local and immediate" section. A generic mention of "cron"
means the in-session `CronCreate` tool, run locally while the user is away.

## Earlier — Emergency stop mode + writing rules

Pinned in `claude_md()` since the first templated CLAUDE.md.
