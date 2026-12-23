#!/bin/bash
# Checks the copy-paste blocks: rule tests, the Alertmanager route, the Collector config. Needs Docker.
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"
P=quay.io/prometheus/prometheus:v3.13.1
A=prom/alertmanager:v0.27.0   # the version this snippet was checked with was not recorded; v0.27.0 is the one lab 10 used
C=otel/opentelemetry-collector-contrib:0.159.0
for t in absent.test.yaml low.test.yaml; do echo "== promtool $t"; docker run --rm -v "$W:/w" -w /w --entrypoint promtool $P test rules $t; done
echo "== amtool am.yaml"; docker run --rm -v "$W:/w" -w /w --entrypoint amtool $A check-config am.yaml
echo "== otelcol validate c.yaml"; docker run --rm -v "$W/c.yaml:/c.yaml" $C validate --config=/c.yaml; echo "exit code $?"
