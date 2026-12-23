# 07. One trace or two? And a trace id on the log line

- `ctx.py`: a caller, a gateway and a service on 127.0.0.1. First the gateway passes the `traceparent` header on, then it drops it. Prints `SAME` or `TWO TRACES`.
- `log.py`: logs one line outside a span and one inside, to show the trace id on the log line.

## Run

```bash
pip install opentelemetry-sdk opentelemetry-distro opentelemetry-instrumentation-logging
bash run.sh
```

How `log.py` was launched in December 2026 was not saved. `run.sh` uses the OpenTelemetry logging instrumentation with log correlation on; that is one way, not necessarily the one used. The SDK version used was not recorded.

## Recorded result (results.md, December 19, 2026)

- Gateway passes `traceparent`: one trace. Gateway drops it: two traces.
- The log line carries a `trace_id` equal to the trace.
