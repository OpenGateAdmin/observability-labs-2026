# 09. Grafana says "no data": check the data source URL

Two data sources for the same Prometheus. `Good` uses the container name (`http://gprom:9090`). `WrongURL` uses `http://localhost:9090`, which inside the Grafana container means Grafana itself.

| File | What it is |
|---|---|
| `ds.yml` | Grafana data source provisioning file |
| `prom.yml` | Prometheus scraping itself every 5s |

Tools: Grafana 13.1.0, Prometheus 3.13.1, in Docker.

## Run

```bash
bash run.sh
```

How this lab was started in December 2026 was not saved; `run.sh` rebuilds it and asks Grafana's health API about each data source. It uses Grafana's default local login (admin/admin) on a throwaway container.

## What to look for

`good` reports healthy; `bad` reports an error reaching Prometheus. No result for this lab is recorded in `results.md` or a log file.
