#!/bin/bash
# Needs Ollama with llama3.2:3b and mistral:7b-instruct pulled, and: pip install -r requirements.txt
PY="$(command -v python3 >/dev/null && echo python3 || echo 'py -3')"
echo "== lab5: short prompt";   $PY lab5.py    # writes lab5-results.json
echo "== lab5b: clearer prompt"; $PY lab5b.py  # writes lab5b-results.json, alerts.txt, answers.json
# lab5c sends the same 40 alerts to a large hosted model through the Claude Code CLI ("claude -p").
# It needs that CLI installed and signed in, and it uses your own account. Uncomment to run:
# $PY lab5c.py
