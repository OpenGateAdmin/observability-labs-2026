# 12. Routine AI work: sending 40 alerts to the right team

40 made-up alerts, 10 each for network, database, security and storage. Each model is asked which team should get each alert.

| File | What it does |
|---|---|
| `lab5.py` | short prompt: "Answer with one word" |
| `lab5b.py` | clearer prompt: one line on what each team owns, alert first. Reads the alert list from `lab5.py` |
| `lab5c.py` | the same 40 alerts to a large hosted model through the Claude Code CLI (`claude -p`, model `haiku`) |
| `alerts.txt`, `answers.json` | the alert list and the right answers, written by `lab5b.py` |
| `lab5-results.json`, `lab5b-results.json` | recorded results, with every miss |

Recorded versions: Python 3.12.13, `ollama` 0.6.5. Models: `llama3.2:3b`, `mistral:7b-instruct`, temperature 0.

## Run

```bash
pip install -r requirements.txt
bash run.sh
```

`lab5c.py` is commented out in `run.sh`: it needs the Claude Code CLI signed in to your own account.

## Recorded result (`lab5-results.json`, `lab5b-results.json`, files dated December 18, 2026)

| Model | Short prompt (lab5) | Clearer prompt (lab5b) |
|---|---|---|
| llama3.2:3b | 15 of 40 right, 11.7 s | 32 of 40 right, 5.1 s |
| mistral:7b-instruct | 30 of 40 right, 3.8 s | 39 of 40 right, 3.8 s |

The output of `lab5c.py` was not saved, so there is no recorded result for the hosted model.
