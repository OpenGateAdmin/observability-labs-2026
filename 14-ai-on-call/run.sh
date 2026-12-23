#!/bin/bash
set -e; cd "$(dirname "$0")"; mkdir -p runs
for m in claude-haiku-5-5 claude-opus-5-5; do
  for a in clean noisy; do ARM=$a python brief.py claude:$m 3; done
  python thin.py claude:$m 3
done
