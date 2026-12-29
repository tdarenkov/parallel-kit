# Build a list

You run this yourself, with `parallel-cli`. Start with the cheapest option that fits, and move up only if it finds too little.

| Option | Cost | Use it for |
| --- | --- | --- |
| Entity Search | $0.005, up to 100 results | Companies or people. Takes seconds |
| FindAll `base` | $0.25 + $0.03 a match | Anything else, or when every result has to be checked against the conditions |
| FindAll `core` | $2 + $0.15 a match | `base` found too little |
| FindAll `pro` | $10 + $1 a match | `core` found too little: rare, hard-to-find matches |

Prices are from December 2026. The CLI's own default is `core`, so always name the generator.

Results go to `parallel-results/` at the root of the current repo. Create it if it's missing, run the commands from the folder that holds it, and pick a short, hyphenated `<name>` that no file there uses.

## 1. Write the request

Say in plain words what belongs on the list and every condition it must meet. Leave out your guesses at what will be on it.

## 2. Dry run, for FindAll only

```bash
OBJECTIVE=$(cat <<'PARALLEL_TEXT'
<the request>
PARALLEL_TEXT
)
parallel-cli findall run "$OBJECTIVE" -g base -n 10 --dry-run --json
```

It shows the kind of entity and the conditions Parallel took from the request, not any results. If they are wrong, reword the request and try again.

## 3. Show it to the user

Show the request, the option, the most matches it may return, and the estimated cost: for example, FindAll `base` with 10 matches is at most $0.55. For FindAll, show the conditions from the dry run too. Start only when they say yes. Moving up to a dearer option, or adding matches or fields, is a new cost and needs a new yes.

## 4. Run it

Shell variables don't last between Bash calls, so set `OBJECTIVE` as in step 2, in the same call that uses it.

**Entity Search** answers at once. `-t` takes `companies` or `people`:

```bash
parallel-cli findall entity-search "$OBJECTIVE" -t companies -n 100 -o "parallel-results/<name>.json"
```

**FindAll** starts, then you wait. `-n` is the most matches to return, from 5 to 1000:

```bash
parallel-cli findall run "$OBJECTIVE" -g base -n 10 --no-wait --json -o "parallel-results/<name>-create.json"
parallel-cli findall poll "<findall_id>" --timeout 1500 -o "parallel-results/<name>.json"
```

Take `findall_id` from the first command's reply, and run the second in the background. If the wait runs out, check `parallel-cli findall status "<findall_id>" --json` and wait again on the same ID; starting again would pay twice.

**More on the same FindAll run**, after a new yes:

- More matches, only if the run reached its limit, and without paying the fixed cost again: `parallel-cli findall extend "<findall_id>" <how many to add> --json`, then wait again.
- A field for every match, such as the CEO: `parallel-cli findall enrich "<findall_id>" '{"type":"object","properties":{"ceo":{"type":"string","description":"CEO name"}}}' -p base --json`, then wait again. It costs $0.01 a match on `base`. The run can say it is complete before the fields are filled in; if they are missing, fetch it again after a few minutes with `parallel-cli findall result "<findall_id>" -o "parallel-results/<name>.json"`.

## 5. Use the list

Know what you have:

- **Entity Search** results aren't checked against the conditions, and carry no sources for why they match.
- **FindAll** checked each match and gives its sources, but nobody has read them. Use only candidates with `match_status: "matched"`.
- Neither promises a complete list.

Tell the user which of these holds, with the list, the cost and the path of the saved file. Commit the files you saved, and only them.
