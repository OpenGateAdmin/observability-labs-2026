#!/bin/bash
# Needs Ollama with llama3.2:3b pulled (ollama pull llama3.2:3b) and: pip install opentelemetry-sdk
# llm.py calls Ollama at host.docker.internal:11434, which works from inside a container.
# To run it straight on your machine, run it in a container (below) or change that address to localhost.
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"
docker run --rm --add-host=host.docker.internal:host-gateway -v "$W:/w" -w /w python:3.12-slim \
  sh -c "pip install -q opentelemetry-sdk && python llm.py && echo '== second call' && python llm.py"
# Note: the second call is only fast if Ollama still has the model loaded from the first one.
