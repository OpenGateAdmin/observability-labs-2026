# 04. PromQL gotchas, tested with promtool

rate vs irate vs increase, `histogram_quantile` without `le`, dividing series with different labels, an alert on a quiet service, and the biggest metric in a real demo.

Tool: `quay.io/prometheus/prometheus:v3.13.1` (promtool) in Docker. All data is simulated in the test files.

## Run

```bash
bash run.sh
```

`prom2.sh` is the script exactly as it ran (Git Bash on Windows). `run.sh` is the same script made portable. Both rewrite `p2/t.yaml` as they go.
The last step (top metrics) needs a running OpenTelemetry Demo with a container named `prometheus`; without it, that step prints nothing useful.

## Recorded result (results.md, December 19, 2026)

- 10/s steady, then 60/s in the last 30s, over 5m: rate 15.3/s, irate 60/s, increase 4,579 (the counter really rose 4,500).
- p99: with `le` 1.25s; without `le`: no result.
- `errs{job,code} / reqs{job}`: nothing. `sum by (job)` on both sides: 0.05. `ignoring(code)`: also 0.05.
- Low traffic: 10 requests, 1 failed: the >5% alert fires. With `and > 50 requests` it stays quiet, and still fires on a busy outage.
- Top metric on the OpenTelemetry Demo: 6,308 series, `traces_span_metrics_duration_milliseconds_bucket` 2,261 (36%).

`run.sh` was run again on December 22, 2026 while preparing this repo: the promtool results matched the list above. The top-metric numbers differ, because they come from whatever the demo has been doing.

Carousels: "Same counter, two answers", "One metric was 36% of all the data", "5 ways a Prometheus alert fails without telling you".
