# 02. Collector memory: why it gets killed, and the setting that saved it

A Collector in a 200 MB container, a backend that is down, and a lot of data, fast:
60 batches of 3,000 spans (`big.json`, 2.9 MB of made-up spans).

| File | memory_limiter |
|---|---|
| `oom-bad.yaml` | defined, but not in the pipeline (no limiter) |
| `oom-pct-1s.yaml` | 80% / 25%, checked every 1s. Rebuilt for this repo: the original file for this case was not kept |
| `oom-pct.yaml` | 80% / 25%, checked every 100ms |
| `oom-good.yaml` | 140 MiB / 40 MiB, checked every 100ms. Not part of the recorded results |

Tool: `otel/opentelemetry-collector-contrib:0.159.0` in Docker.

## Run

```bash
bash run.sh              # all four
bash run.sh oom-pct      # one
```

The exact commands of the December 2026 run were not saved. `run.sh` rebuilds the setup described in `results.md` (`--memory 200m`, no `backend` container, 60 posts of `big.json`).

## Recorded result (results.md, December 19, 2026)

- No limiter: OOMKilled, exit code 137.
- Limiter 80%/25% at 1s: OOMKilled.
- Limiter 80%/25% at 100ms: survived. 23 batches accepted, 37 refused.

`run.sh` was run once on December 22, 2026 while preparing this repo, on the same laptop: no limiter and 1s were OOMKilled (exit 137); 100ms survived (24 of 60 batches accepted), and so did `oom-good.yaml` (20 accepted). In the killed cases, the "accepted" count includes batches taken before the container died.

Your counts will differ with your machine and Docker version. The limiter saves the Collector, not the data: refused batches are still lost unless the sender retries.

Carousel: "Your OpenTelemetry Collector keeps dying".
