# Fill in a list you already have

You run this yourself, with `parallel-cli`. Parallel looks up the facts you ask for, once for each row.

| Processor | Cost a row | Use it for |
| --- | --- | --- |
| `lite` | $0.005 | Basic facts |
| `base` | $0.01 | Standard facts. Start here |
| `core` | $0.025 | Facts that need several sources compared |
| `pro` | $0.10 | Facts that take real research |

A row costs the same however many facts you ask for. Prices are from December 2026. Always name the processor: without one, Parallel picks it when the run starts, and the cost can't be known beforehand.

Results go to `parallel-results/` at the root of the current repo. Create it if it's missing, run the commands from the folder that holds it, and pick a short, hyphenated `<name>` that no file there uses.

## 1. Dry run

Say in plain words which facts you want for each row. The dry run is free:

```bash
INTENT=$(cat <<'PARALLEL_TEXT'
<the facts you want>
PARALLEL_TEXT
)
parallel-cli enrich run --source-type csv --source "<input.csv>" --target "parallel-results/<name>.csv" --source-columns '[{"name":"company","description":"Company name"}]' --intent "$INTENT" --processor base --dry-run --json
```

For rows that aren't in a file, replace the three `--source` options with `--data '[{"company":"Google"},{"company":"Microsoft"}]'`.

Check that `row_count` and the source columns are right.

## 2. Show it to the user

Show the facts you will ask for, the number of rows, the processor, and the cost: rows times the price. Start only when they say yes.

## 3. Run it

Run the same command with `--no-wait` in place of `--dry-run`, setting `INTENT` again in the same call. Take `taskgroup_id` from the reply, then wait in the background:

```bash
parallel-cli enrich poll "<taskgroup_id>" --timeout 1500 --output "parallel-results/<name>.json"
```

If the wait runs out, check `parallel-cli enrich status "<taskgroup_id>" --json` and wait again on the same ID; starting again would pay twice. With `--no-wait`, the `--target` file isn't written: the result is this JSON file, with `input` and either `output` or `error` for each row.

## 4. Use the result

Know what you have: the saved file carries no sources, so nothing in it has been checked. Some rows may have failed; count the ones with `error`.

Tell the user both, with the result, the cost and the path of the saved file. If they want a CSV, write a new one, match rows by their `input`, not their order, and leave the input file as it was. Commit the files you saved, and only them.
