#!/bin/bash
# The six "Collector is running, where is my data?" checks, one after another.
# Written for this repo from the configs that were used for the carousel. The exact commands of
# the December 2026 run were not saved, so this script is a reconstruction. Needs Docker.
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"
C=otel/opentelemetry-collector-contrib:0.159.0
docker network create fixlab >/dev/null 2>&1 || true
up(){ docker rm -f nd >/dev/null 2>&1; docker run -d --name nd --network fixlab -v "$W/$1:/etc/otelcol-contrib/config.yaml" $C >/dev/null; sleep 4; }
send(){ # host port path count
  docker run --rm --network fixlab -v "$W:/d" curlimages/curl:latest -s -o /dev/null -w "%{http_code}\n" \
    -H 'Content-Type: application/json' --data-binary @/d/one.json "http://$1:$2/v1/traces" 2>&1; }

echo "== 1. Does the config load? (typo.yaml names an exporter that does not exist)"
docker run --rm -v "$W/typo.yaml:/c.yaml" $C validate --config=/c.yaml; echo "exit code $?"

echo "== 2. Is it listening where you think? (a-bad.yaml has no endpoint, a-good.yaml sets 0.0.0.0)"
for f in a-bad a-good; do up $f.yaml; echo "-- $f"; docker logs nd 2>&1 | grep "Starting GRPC server" | grep -oE '"endpoint": "[^"]*"' | head -1; done

echo "== 3. Right port for the protocol? (same HTTP request to 4317 and 4318)"
up both.yaml
for p in 4317 4318; do echo "-- :$p"; docker run --rm --network fixlab -v "$W:/d" curlimages/curl:latest -s -S \
  -H 'Content-Type: application/json' --data-binary @/d/one.json "http://nd:$p/v1/traces" 2>&1 | head -2; echo; done

echo "== 4. Is the receiver in a pipeline? (unused.yaml defines hostmetrics but never uses it)"
up unused.yaml; docker logs nd 2>&1 | grep -iE "hostmetrics|error|warn" | cut -c1-200 | head -5; echo "(no lines above = no mention of hostmetrics)"

echo "== 5. Is anything arriving? (both.yaml uses the debug exporter, verbosity detailed)"
up both.yaml; send nd 4318; sleep 1; docker logs nd 2>&1 | grep -E -- "-> service\.name|^ *Name +:|^ *Kind +:" | head -6

echo "== 6. Is it getting out the other side? (deadend.yaml exports to a backend that does not exist, retries off)"
up deadend.yaml; for i in 1 2 3 4 5; do send nd 4318; done; sleep 2
docker run --rm --network container:nd curlimages/curl:latest -s http://localhost:8888/metrics \
  | grep -E "^otelcol_(receiver_accepted_spans|exporter_sent_spans|exporter_send_failed_spans)" | sed -E 's/\{[^}]*\}//'
docker rm -f nd >/dev/null
