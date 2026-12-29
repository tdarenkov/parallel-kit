---
name: lookup
description: Look anything up on the web. Use it for every fact from outside this repo, including ones you think you remember, and for every web page you need to read, in place of WebSearch, WebFetch and `curl`.
---

# Look something up

The lookup agent does the searching and reading; you hand it a question and judge what comes back. This holds for every lookup in the session.

## 1. Hand over

Start a fresh `parallel-kit:lookup-agent` with the Agent tool. It doesn't see this conversation, so give it as much context as you can:

- the question, and what the answer is for;
- what is already known, tried or ruled out;
- any URLs to read.

For example:

> What EV tax credits and rebates apply to small businesses in California, and how do they differ for leasing vs buying?
>
> This is for a 12-person bakery in Oakland choosing between leasing and buying two delivery vans this spring. They already know about the federal credit, so the state and local programs matter most. They need amounts, deadlines and who qualifies.

How to search, and in which mode, is the agent's job. Independent questions get one agent each, started together.

If you can't start agents, report what needs looking up to whoever started you.

## 2. Check the report

Each report opens with "Did this answer your question? Why or why not?" Answer that for yourself before you reply. Read the end too, where the agent says what it didn't look at or couldn't settle.

- **Answered:** reply, with the links your answer rests on.
- **Something is missing:** send the same agent back with SendMessage. Say what is missing and what would settle it. For example: "You found the state rebate, but not whether a leased van qualifies. Look for the program's own rules on leasing, and tell me if they don't say."
- **Still not answered after you sent the agent back:** open `parallel-kit:research` to go deeper. It is paid, so it shows the user the question first and waits for their yes.

If you are working on a ticket or doc and the lookup decides something in it, write the answer and its links there: the raw files in `/tmp` don't last.
