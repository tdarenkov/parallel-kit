---
name: research
description: Go deeper when a lookup wasn't enough. Nearly always deep research, a paid run that returns a long cited report; for a missing list, FindAll or enrichment. Use it when a lookup has fallen short, or when the user asks for any of these.
---

# Go deeper

You are here because an earlier lookup didn't answer the question. If there hasn't been one yet, open `parallel-kit:lookup` first, unless the user specifically asked for 'deep research', 'find all' or enrichment.

What is still missing decides what to do:

- **An answer:** deep research, below. This is nearly always the case.
- **A list to build**, "find all X" or "every Y that…": read [references/findall.md](references/findall.md) and follow it instead.
- **Facts to fill in for a list you already have:** read [references/enrichment.md](references/enrichment.md) and follow it instead.

## 1. Write the question

Write it from the gap the lookup left:

- what we know, from the lookup and the user;
- what is still open;
- what the user needs in order to decide.

Leave out your guesses at the answer: they steer the research. Keep it plain, specific and short. The question is all that Parallel and the research agent get, so it has to make sense on its own.

For example:

> Which California state and local rebates for electric delivery vans can a small business in Oakland still get if it leases the vans instead of buying them?
>
> We know that a state rebate exists and what it pays on a purchase. The program's page doesn't say whether a leased van qualifies, or who receives the money, the business or the leasing company. A 12-person bakery is choosing between leasing and buying two vans this spring, and needs the leasing rules, amounts and deadlines for each program.

## 2. Show it to the user

Show the exact question. Start only when they say yes. Do this every time, for follow-ups too, and when the user asked for the research themselves.

## 3. Start the agent

A run takes from a few minutes to over an hour.

**A question:** start `parallel-kit:research-agent` with the Agent tool. The prompt is the question the user approved, and nothing else:

```
Agent(
  subagent_type: "parallel-kit:research-agent",
  description: "Van leasing rebates",
  prompt: "Which California state and local rebates for electric delivery vans can a small business in Oakland still get if it leases the vans instead of buying them? We know that…"
)
```

**A follow-up:** send it to the same agent, which still has the first report:

```
SendMessage(
  to: "<the agent's ID>",
  message: "Follow-up question: The report says the leasing company receives the state rebate. Does it have to pass the money on to the business that leases the van?"
)
```

If that agent is gone, for example in a later session, start a new one and add the earlier report to the prompt:

```
Follow-up question: <the question>
Earlier report: parallel-results/van-leasing-rebates-ultra-<run_id>.json
```

## 4. Check what comes back

The report is the answer. The agent sums it up and says which claims hold up at their sources; read the report itself when you need more.

Commit the two report files, and only them.

Did this answer the question? Why or why not?

- **Answered:** reply to the user yourself, with the links, what didn't hold up or couldn't be checked, the cost and the path of the saved report.
- **Something is missing:** write it as a follow-up question, show it to the user, and on a yes send it as in step 3.
- **The run failed:** tell the user. A new run needs a new yes.
- **The agent stopped while the run was still going:** send it back to wait for the same run. This needs no new yes; starting again would pay twice.
