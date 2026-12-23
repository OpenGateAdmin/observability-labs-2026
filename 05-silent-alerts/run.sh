#!/bin/bash
# Runs the alert-rule unit tests with promtool from Prometheus 3.13.1. Needs Docker.
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"
P=quay.io/prometheus/prometheus:v3.13.1
for t in absent.test.yaml for.test.yaml f1m.test.yaml; do
  echo "== $t"; docker run --rm -v "$W:/w" -w /w --entrypoint promtool $P test rules $t
done
