# 01. The Collector is running. Where is the data?

Six checks, in order, for an OpenTelemetry Collector that starts but sends nothing.

| File | What it is |
|---|---|
| `typo.yaml` | pipeline names an exporter `debgu` that does not exist (check 1) |
| `a-bad.yaml` / `a-good.yaml` | OTLP gRPC with no endpoint vs `0.0.0.0:4317` (check 2) |
| `both.yaml` | gRPC on 4317 and HTTP on 4318, debug exporter at `detailed` (checks 3 and 5) |
| `unused.yaml` | `hostmetrics` receiver defined but in no pipeline (check 4) |
| `deadend.yaml` | exports to `http://backend:4318`, which does not exist, retries off (check 6) |
| `one.json` | one made-up span: `checkout`, `POST /pay` |

Tool: `otel/opentelemetry-collector-contrib:0.159.0` in Docker.

## Run

```bash
bash run.sh
```

`run.sh` was written for this repo from the configs above. The exact commands of the December 2026 run were not saved.

## What to look for

1. `validate` fails and names the missing exporter.
2. The startup log shows the address OTLP listens on. With no endpoint it is localhost only, so other containers cannot reach it.
3. HTTP sent to the gRPC port fails; the same request to 4318 is accepted.
4. Nothing in the log says `hostmetrics` was skipped.
5. The debug exporter prints the span (`service.name`, `Name`, `Kind`).
6. `otelcol_receiver_accepted_spans` counts the spans, `otelcol_exporter_sent_spans` stays at 0 and `otelcol_exporter_send_failed_spans` rises, even though every request got `200`.

No result for this lab is recorded in `results.md` or a log file. The carousel "The Collector is running. Where's your data?" shows the output captured at the time.

`run.sh` was run once on December 22, 2026 while preparing this repo. It printed: `debgu` not configured (exit 1); `127.0.0.1:4317` with no endpoint vs `[::]:4317`; `Received HTTP/0.9` on 4317 vs `{"partialSuccess":{}}` on 4318; no mention of `hostmetrics`; the `checkout` / `POST /pay` span; and 5 accepted, 0 sent, 5 failed after five `200` replies.
