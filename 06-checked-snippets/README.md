# 06. Copy-paste blocks, checked

The short snippets shown on screen, each one run through its own checker.

| File | Checked with |
|---|---|
| `absent.rules.yaml` + `absent.test.yaml` | promtool: `absent(up)` fires after the data stops |
| `low.rules.yaml` + `low.test.yaml` | promtool: error-rate alert with a traffic floor, plus an always-on Watchdog |
| `am.yaml` | amtool: route the Watchdog to an outside check (`example.com` is a placeholder URL) |
| `c.yaml` | `otelcol validate`: rename + redact processors, exporter batching, a file-backed queue |

## Run

```bash
bash run.sh
```

Tools: Prometheus 3.13.1, Collector contrib 0.159.0. The Alertmanager version used for this check was not recorded; `run.sh` uses v0.27.0.

## Recorded result (results.md, December 19, 2026)

promtool passes at 20m (data gone at 10m + 5m lookback + 2m `for`), low traffic and Watchdog rules pass, the Alertmanager route is valid, and the Collector rename/redact/queue/batch config validates.

Re-run on December 22, 2026 while preparing this repo: all four checks passed.
