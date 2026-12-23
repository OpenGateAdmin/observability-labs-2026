# 08. Your AI feature is slow. Trace it.

`llm.py` asks a local model one question inside an OpenTelemetry span with GenAI attributes (`gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, ...) and prints how long Ollama spent loading, reading the prompt and generating.

## Run

Needs [Ollama](https://ollama.com) with `llama3.2:3b` (`ollama pull llama3.2:3b`) and Docker.

```bash
bash run.sh
```

`llm.py` calls Ollama at `host.docker.internal:11434`, so `run.sh` runs it in a container. To run it directly, change that address to `localhost`.

## Recorded result (results.md, December 19, 2026; llama3.2:3b on one PC)

- Call 1: 17.0s, of which 16.9s was model load. Call 2: 0.8s.
- 36 tokens in; 46 and 37 out.
- Asked what an SLO does, it answered "Student Learning Outcomes" both times.

Carousel: "Your AI feature is slow. Trace it."
