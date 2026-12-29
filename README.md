# parallel-kit

**[Parallel](https://parallel.ai), set up for agents.**

A Claude Code plugin that puts the best of Parallel's web tools in one place, so your sessions and subagents use the right one at the right time without you thinking about it.

> Not affiliated with Parallel Web Systems. This kit is built on their [`parallel-cli`](https://docs.parallel.ai/integrations/cli) and their own [agent skills](https://github.com/parallel-web/parallel-agent-skills).

## Why I built this

Parallel is the best web platform for agents I've used. It has already solved most of what makes agents bad at the web:

| Problem | What Parallel ships |
| --- | --- |
| Search results are links, not answers | Search returns ranked excerpts written to be answered from directly |
| Reading a page means pulling the whole page | Extract returns clean text, from articles, PDFs and JavaScript-heavy sites |
| A broad question needs a real report | [Deep research](https://github.com/parallel-web/parallel-agent-skills/blob/main/skills/parallel-deep-research/SKILL.md): a cited report, from cents to a few dollars by processor |
| "Find every X that Y" | [FindAll](https://github.com/parallel-web/parallel-agent-skills/blob/main/skills/parallel-findall/SKILL.md): a structured list of matching entities, with evidence |
| A list that needs facts filled in | [Enrichment](https://github.com/parallel-web/parallel-agent-skills/blob/main/skills/parallel-data-enrichment/SKILL.md): web-sourced columns added to your rows |

The problem isn't the tools. It's using them well without you steering every step.

### #1: Your session shouldn't have to know how to search

**The Problem**: a session left to itself runs one search, answers from the excerpts, or answers from memory. If it does read the pages, they fill its context.

**The Fix**: [`lookup`](./skills/lookup/SKILL.md). Your session hands its question and context to the [lookup agent](./agents/lookup-agent.md), which knows Parallel's advice on searching. The agent searches, reads the pages its answer rests on, and searches again until it can answer. Your session gets back a short report with sources. The report opens by asking "Did this answer your question? Why or why not?" and ends with what the agent couldn't settle. Several lookups can run side by side.

### #2: Going deep shouldn't need babysitting

**The Problem**: a deep research run is only as good as its question, and an agent that writes the question tends to steer it with guesses. Then the report arrives, and nobody checks whether its sources say what it claims.

**The Fix**: [`research`](./skills/research/SKILL.md), for when a lookup wasn't enough.

- **The question comes from the gap.** The session writes down what the lookup found, what is still open and what you need to decide, and leaves out its guesses.
- **It doesn't start without your yes.** You see the exact question every time, follow-ups included. The research agent chooses the depth: $0.10 or $0.30 for a first run, usually less for a follow-up, and up to $2.40 only when a $0.30 run didn't settle the question. Lookups need no yes: a search costs about 1.5 cents, a page read a tenth of a cent. All of it is billed to your Parallel account.
- **The sources get checked.** The [research agent](./agents/research-agent.md) waits for the report, reads all of it, opens the sources behind the claims that matter, and says what holds up, what doesn't and what it couldn't check.
- **The result is kept.** It lands in `parallel-results/` in your repo, and your session commits those files and nothing else.

**Follow-ups** build on the earlier run. Its ID stays in the files in `parallel-results/`, so a later session can pick it up. Each follow-up is a new paid run.

**Lists** are the rare case. To build one, your session starts with the cheapest option that fits: Entity Search ($0.005) for companies and people, otherwise FindAll on `base` (about $0.55 for 10 matches). To fill in a list you already have, it uses enrichment. It shows you the request and the estimated cost first, and says how far the results have been checked.

## How it fits together

```mermaid
flowchart LR
    Q[Your session has a question] -->|question + context| L[Lookup agent]
    L -->|searches and reads, until it can answer| L
    L -->|report + what it couldn't settle| C{Did this answer it?}
    C -->|yes| A[Your answer]
    C -->|something is missing| L
    C -->|still not answered| S[Writes a question from the gap, waits for your yes]
    S -->|the question| R[Research agent]
    R -->|reads the report, checks its sources| A
    S -.->|a list is missing| F[Entity Search, FindAll or enrichment]
    F -.-> A
```

### Who can spend

A [small mod](./hooks/register.js) lets only your main session start the research agent. It isn't a lock: `parallel-cli` is signed in for the whole machine, so a subagent that runs a paid command itself is not stopped.

A subagent that can open skills and start agents can use `lookup` too. One that can't, such as Claude Code's Explore, reports what needs looking up to your session.

### What I kept from Parallel, and what I left out

| Parallel's skill | In the kit |
| --- | --- |
| `parallel-web-search`, `parallel-web-extract`, `parallel-subagent` | Rewritten as one `lookup-agent`, with the search advice from Parallel's docs |
| `parallel-deep-research` | Rewritten as the `research-agent`, which reads the whole report and checks its sources |
| `parallel-findall`, `parallel-data-enrichment` | Shortened, as two files behind `research`. Ours start with the cheapest option and show the cost first |
| `status`, `result` | Left out: the research agent's own instructions cover both |
| Parallel's MCP server | Left out: the CLI saves every result to a file, and the MCP server has no FindAll or enrichment |
| `parallel-cli-setup` | Replaced by `setup` |
| `parallel-monitor`, `parallel-memory`, `parallel-mcp-setup`, `parallel-search-setup`, `parallel-search-evaluation`, `parallel-api`, `migrate-to-parallel` | Left out: for building on Parallel, not for using it in a session |

## Installation

You need Claude Code v2.1.358 or later, and a [Parallel account](https://platform.parallel.ai).

### 1. Get the plugin

```bash
claude plugin marketplace add tdarenkov/claude-plugins
claude plugin install parallel-kit@tdarenkov
```

### 2. Run `/parallel-kit:setup`

In a Claude Code session, once per machine. It will:

- Offer to remove Parallel's own plugin, which competes with this kit's `lookup`
- Install and sign in `parallel-cli`, if needed
- Offer to remove skill names left in your named agents by earlier versions
- Offer to turn on auto-update
- Run one real lookup to show it works

Run it again any time; it redoes only what failed.

### 3. That's it.

## Updating

Setup offers to turn on auto-update (or turn it on yourself: `/plugin`, **Marketplaces**, `tdarenkov`). Updates then arrive in the background and load on `/reload-plugins` or the next session.

Without it, update by hand:

```bash
claude plugin update parallel-kit@tdarenkov
```

## Reference

- **[lookup](./skills/lookup/SKILL.md)**: everything your session looks up on the web, through the lookup agent.
- **[research](./skills/research/SKILL.md)**: going deeper when a lookup wasn't enough. Deep research through the research agent, or FindAll and enrichment for lists.
- **[setup](./skills/setup/SKILL.md)**: set up the plugin on this machine, or check it again. Only you can start it.

Issues are welcome. Changes: [CHANGELOG.md](CHANGELOG.md). License: [MIT](LICENSE).
