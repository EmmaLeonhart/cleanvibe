---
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
python .claude/scripts/needs.py add --kind action --needs body --title "Renew the domain" \
  --do "Log in to the registrar and renew example.com for a year." \
  --blocks "The site going live." --where "any device with a browser"
```

A decision or anything else that needs their attention carries the exact
question:

```
python .claude/scripts/needs.py add --kind decision --needs attention --title "Domain for the site" \
  --question "Should the site go on example.com or example.org?" \
  --do "Choose the domain; by default it goes on example.com." --default "example.com" \
  --blocks "The site going live." --where "anywhere"
```

A conversation:

```
python .claude/scripts/needs.py add --kind conversation --title "Talk through the session review" \
  --question "Can we go over the session review's findings together now?" \
  --do "Go over the review's findings together and decide what changes." \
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
