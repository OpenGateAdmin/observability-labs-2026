#!/bin/bash
# Two Grafana data sources for the same Prometheus: one by container name, one by "localhost".
# How this lab was started in December 2026 was not saved; this script rebuilds it. Needs Docker.
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"
docker network create gflab >/dev/null 2>&1 || true
docker rm -f gprom gf >/dev/null 2>&1
docker run -d --name gprom --network gflab -v "$W/prom.yml:/etc/prometheus/prometheus.yml" quay.io/prometheus/prometheus:v3.13.1 >/dev/null
docker run -d --name gf --network gflab -p 3000:3000 -v "$W/ds.yml:/etc/grafana/provisioning/datasources/ds.yml" grafana/grafana:13.1.0 >/dev/null
echo "waiting for Grafana..."; for i in $(seq 1 30); do curl -s localhost:3000/api/health >/dev/null && break; sleep 2; done
# admin/admin is the default login of a fresh local Grafana container.
for uid in good bad; do echo "== data source $uid"; curl -s -u admin:admin "localhost:3000/api/datasources/uid/$uid/health"; echo; done
echo "Open http://localhost:3000 (admin/admin) to look. Clean up: docker rm -f gprom gf"
