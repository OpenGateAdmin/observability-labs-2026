#!/usr/bin/env bash
# Lab 15: does the agent's "done" match reality? Needs Docker, Python 3.12+, and the Claude Code CLI signed in (set CLAUDE_EXE if not on PATH).
set -e
cd "$(dirname "$0")"
python -m venv .venv && . .venv/bin/activate 2>/dev/null || . .venv/Scripts/activate
pip install -q -r requirements.txt && python -m playwright install chromium
docker run -d --rm --name lab15-jaeger -p 26686:16686 -p 14318:4318 jaegertracing/jaeger:2.5.0
python app.py & APP=$!; sleep 2
for m in claude:claude-haiku-5-5 claude:claude-opus-5-5; do for a in plain verify; do python agent.py $m 3 $a; done; done
python summary.py
echo "Traces: http://localhost:26686  (search service computer-use-agent, tag error=true)"
kill $APP
