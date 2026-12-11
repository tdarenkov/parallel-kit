"""When the main session ends a turn whose last lookup was a search, hold the turn once and ask whether the excerpts are enough.

Three events keep one small record per session, in the temp folder:

- PostToolUse (Skill): a parallel-kit:search or parallel-kit:extract by the main session is noted as the turn's last
  lookup. A search that was only launched (`"background": true` in `tool_response`) is also counted as still running.
- UserPromptSubmit: a search's task notification, recognised by its summary `Agent "/parallel-kit:search …" finished`,
  is one search back, and the turn's last lookup if the record holds none (a session resumed, or the record lost).
  Any other task notification changes nothing. Every other prompt starts a new turn.
- Stop: if the last lookup was a search, no search is still running and the turn was not held before, the stop is
  blocked with the question. The next stop of the same turn goes through, whatever the session did.

If Claude Code changes the shape of the Skill result or of the task notification, the hook stops asking without an error.
"""
import json
import os
import re
import sys
import tempfile
import time

LOOKUP = re.compile(r"^(?:parallel-kit:)?(search|extract)$")
NOTIFICATION = re.compile(r"\s*<task-notification>")
SEARCH_REPORT = re.compile(r"<task-notification>.*?<summary>[^<]*parallel-kit:search", re.S)
RUNNING_FOR = 600   # seconds a launched search counts as running if its report never arrives
QUESTION = (
    "Stop and think. Your reply uses search results that you saw only as excerpts. Do the excerpts truly answer the "
    "question behind your search, the user's or your own? Do one of these before you end this turn:\n"
    "- The results missed the point: search again, with a sharper question or in `advanced` mode.\n"
    "- Your reply rests on some of the pages: extract those pages and read them. Not every result, only the ones your "
    "reply rests on.\n"
    "- The excerpts are enough: say in one line why."
)
NEW = {"last": None, "running": [], "asked": False}


def state_path(session):
    return os.path.join(tempfile.gettempdir(), "parallel-kit-stop-" + re.sub(r"[^\w-]", "_", session or ""))


def load(session):
    try:
        return {**NEW, **json.load(open(state_path(session)))}
    except (OSError, ValueError):
        return dict(NEW)


def step(state, event, now):
    """The record after this event, and the question when the stop is to be held."""
    state = {**state, "running": [t for t in state["running"] if now - t < RUNNING_FOR]}
    kind = event.get("hook_event_name")
    if kind == "PostToolUse":
        found = LOOKUP.match((event.get("tool_input") or {}).get("skill", ""))
        if not found or event.get("agent_id"):
            return state, None
        response = event.get("tool_response")
        launched = isinstance(response, dict) and response.get("background") is True
        if found.group(1) == "search" and launched:
            state["running"] = state["running"] + [now]
        return {**state, "last": found.group(1)}, None
    if kind == "UserPromptSubmit":
        prompt = event.get("prompt") or ""
        if SEARCH_REPORT.search(prompt):
            return {**state, "running": state["running"][1:], "last": state["last"] or "search"}, None
        if NOTIFICATION.match(prompt):
            return state, None
        return {**state, "asked": False, "last": state["last"] if state["running"] else None}, None
    if kind == "Stop" and state["last"] == "search" and not state["running"] and not state["asked"]:
        return {**state, "asked": True}, QUESTION
    return state, None


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    session = event.get("session_id", "")
    before = load(session)
    after, question = step(before, event, time.time())
    if after != before:
        with open(state_path(session), "w") as f:
            json.dump(after, f)
    if question:
        print(json.dumps({"decision": "block", "reason": question}))


if __name__ == "__main__":
    main()
