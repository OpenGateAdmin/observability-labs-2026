# 03. Collector pipeline recipes, tested

Drop health checks, rename an attribute, redact emails, batch in the exporter, and see what a full queue does.

| File in `o2/` | What it tests |
|---|---|
| `health.yaml`, `health2.yaml` | filter `/healthz` spans: older `traces.span` syntax and newer `trace_conditions` |
| `ottl.yaml` | rename `http.method` to `http.request.method` |
| `redact.yaml` | replace email addresses in every attribute, delete `user.ssn` |
| `batch.yaml`, `batchold.yaml` | `sending_queue.batch` on the exporter vs the `batch` processor |
| `queue.yaml` | `queue_size: 5`, dead backend, 12 requests |
| `mix.json`, `one.json` | made-up spans (60 health checks + 40 payments; one payment with a fake email and SSN) |

Tool: `otel/opentelemetry-collector-contrib:0.159.0` in Docker.

## Run

```bash
bash run.sh
```

`otel2.sh` is the script exactly as it ran (Git Bash on Windows). `run.sh` is the same script made portable; it also creates the `fixlab` Docker network. Both rewrite the files in `o2/`.

## Recorded result (results.md, December 19, 2026)

- Filter health checks: 100 spans in, 60 filtered, 40 sent. Both syntaxes worked.
- Rename `http.method` to `http.request.method`: worked (debug output).
- Redact: emails replaced in every attribute, `user.ssn` deleted.
- `sending_queue.batch` validates; the batch processor printed no deprecation notice at start.
- `queue_size` 5, dead backend, 12 requests: first 5 got 200, next 7 got 503. Queue size 5 / capacity 5, enqueue_failed 7.
