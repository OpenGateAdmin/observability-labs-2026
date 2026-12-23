# 10. It installed. Is it done?

A made-up "orders" service on two sites, all in Docker. Site A sits next to its four dependencies (database, cache, directory, payment API). Site B reaches them through a small firewall. Planted problems: site B's firewall does not pass the database port, site B cannot resolve the cache's name, the health page always says UP, monitoring watches site A only, alerts only on "host down", and sends to the default team.

| File | What it is |
|---|---|
| `compose.yml`, `fw.yml` | the two sites, dependencies, firewall, Prometheus, Alertmanager, alert receiver |
| `svc.py` | every stand-in service in one file (orders app, payment API, firewall, alert hook) |
| `before/`, `after/` | Prometheus, rules and Alertmanager config before and after the fixes |
| `check.sh` | the end-of-build checker: from each site, reach each dependency by name on the right port |
| `run.sh` | runs the whole lab, before and after |
| `run.json`, `runs/log.txt`, `runs/alerts-after.jsonl` | results of run 2 (December 21, 2026) |
| `runs/log-run1.txt` | run 1, from an earlier version of `run.sh` (200 orders per site) |

Images: `prom/prometheus:v3.13.1`, `prom/alertmanager:v0.27.0`, `postgres:16-alpine`, `redis:7-alpine`, `python:3.12-alpine`. The Postgres password in `compose.yml` is a throwaway value for this lab only.

## Run

```bash
bash run.sh      # about 25 minutes; writes runs/log.txt and data/alerts.jsonl
```

Uses host ports 19090 (Prometheus) and 19093 (Alertmanager).

## Recorded result (run 2, December 21, 2026, `runs/log.txt` and `run.json`)

- "Installed" checks: 6 of 6 green (both running, both health pages 200, both reach the directory).
- 50 orders per site: site A 50 ok, site B 0 ok / 50 failed.
- Checker: 8 checks, 6 pass. Site B: database "port closed", cache "name does not resolve".
- Monitoring before: 1 target. Failing orders, then the payment API stopped: 0 alerts.
- After the fixes: checker 8 of 8; 50 of 50 orders at both sites; 2 targets. Payment API stopped: first alert after 42 s, to `orders-oncall`, for both sites (`OrdersDependencyDown`, `OrdersFailing`).
- Run 1 (`runs/log-run1.txt`): first alert after 272 s, site A only.
