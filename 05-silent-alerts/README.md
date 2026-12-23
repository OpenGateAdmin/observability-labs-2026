# 05. Alerts that go quiet

Rule unit tests for two of the five ways an alert fails silently. The other three (labels that don't match, too little traffic, the Watchdog) are in lab 04 (`p2/`) and lab 06.

| File | What it tests |
|---|---|
| `absent.rules.yaml` + `absent.test.yaml` | series vanish: `rate(...) < 1` and `up == 0` find nothing; `absent(up)` fires |
| `for.rules.yaml` + `for.test.yaml` | 2-minute outage: `for: 5m` never fires (checked every 30s to 24.5 minutes) |
| `f1m.test.yaml` | the same outage with `for: 1m` (uses `for.rules.yaml`). Written for this repo, see below |

Tool: `quay.io/prometheus/prometheus:v3.13.1` (promtool) in Docker. Simulated data, 15s samples.

## Run

```bash
bash run.sh
```

Every test should print `SUCCESS` (it did on December 22, 2026).

## Recorded result (results.md, December 19, 2026)

- `for: 5m` vs `for: 1m` on a 2-minute outage: never vs 90 seconds in (15s data).

The test file for the `for: 1m` case was not kept in a form that reproduces that number. `f1m.test.yaml` was written on December 22, 2026 from the same input series: there the 1m rule first fires at 675s, 60 seconds after the first error sample (615s), and is resolved by 900s. Read "90 seconds in" as one run's count, measured from a start point the saved files do not show.

Carousel: "5 ways a Prometheus alert fails without telling you".
