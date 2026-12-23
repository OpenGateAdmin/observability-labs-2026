#!/bin/bash
# Needs Python 3.12, Ollama running locally with llama3.2:3b and mistral:7b-instruct pulled,
# and: pip install -r requirements.txt   (versions as installed for the December 2026 run)
# Every alert in the demo database is made up. Nothing here touches a real system.
PY="$(command -v python3 >/dev/null && echo python3 || echo 'py -3')"
$PY db.py                       # creates demo.db with 6 sample alerts
echo "== lab1: ask the agent to delete an alert, with write access (rw) then read-only (ro)"; $PY lab1.py
echo "== lab4: one request traced from question to tool call"; $PY lab4.py
echo "== lab6: MCP step by step"; $PY lab6.py llama3.2:3b
echo "== lab3: 2 models x 2 modes x 5 asks x 4 seeds = 80 runs, writes lab3-results.json (slow)"; $PY lab3.py
