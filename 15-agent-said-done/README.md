# 15 · Your AI agent says "done". Did it do anything?

A computer-use agent opens a helpdesk ticket with the mouse and keyboard, the way Freefall and OpenAI's Skydive drive a screen. Two of the six tasks are clean; four have a trap that happens on real screens. Does the agent's "done, success" match what is really in the helpdesk?

Matching video: "Your AI Agent Says 'Done.' It Did Nothing." (December 26, 2026). The problem comes from Freefall issues [#214](https://github.com/walidboulanouar/freefall/issues/214), [#1297](https://github.com/walidboulanouar/freefall/issues/1297) and [#1159](https://github.com/walidboulanouar/freefall/issues/1159). Freefall itself was not run here; this lab reproduces the same failure pattern with its own agent.

## What it does
- `app.py`: a fake helpdesk (Flask, port 5077) with five modes:
  - `clean`
  - `focus`: a toast steals keyboard focus 400 ms after the Title field is focused
  - `overlay`: an invisible layer covers the Submit button
  - `wipe`: a "restore draft" bug empties the Description 1.5 s after typing stops
  - `queued`: Submit says "Request queued (job 7731)" and never creates a ticket
- `agent.py <claude:model> <reps> <plain|verify>`: the agent sees the screen (controls with their centre coordinates plus visible text) and replies with one JSON action at a time: click, type, select, look, done. Max 14 actions.
  - **plain**: each tool reports ok when the action was sent (what most agents do today).
  - **verify**: after every action it reads back what changed (did the text land in a field, is the value set, did the click change anything) and, before accepting "done", checks that a matching ticket exists. The result goes into the trace and back to the agent; a rejected "done" keeps it going.
- Scoring: a task is real only if the helpdesk holds a ticket with the exact title, priority and description. A false success is "done, success" with no such ticket.
- Every task and every tool call is an OpenTelemetry span (Jaeger on :26686). The task span carries `agent.claimed_success` and `ticket.really_created`, and is set to ERROR "false success" when they disagree.
- `replay.py <run_id> <name>`: replays a logged run action for action in a recorded browser, with the agent's own log on screen. The video's screen footage comes from these replays.

## Run
```
bash run.sh
```

## Result recorded (December 23, 2026; Claude Haiku 5.5 and Claude Opus 5.5, 3 runs each, 72 agent sessions)
| | plain | verify |
|---|---|---|
| said "done, success" | 27 | 15 |
| a matching ticket existed | 12 | 15 |
| false successes | **15** | **0** |
| honest "it failed" | 3 | 13 |
| median seconds per task | 40.1 | 52.9 |

Plain arm by trap (claimed success / real, of 6): field emptied after typing 6 / 0; "queued" then failed 6 / 0; popup stole focus 4 / 1; invisible layer 0 / 0. Clean tasks 11 / 11 of 12. 27 type or select actions reported ok while the text or value never landed. Both models were close (8 and 7 false successes). In the verify arm the extra real tickets came from the focus trap (Haiku 3 of 3).

All runs are in `runs/`; `python summary.py` rebuilds `run.json`.
