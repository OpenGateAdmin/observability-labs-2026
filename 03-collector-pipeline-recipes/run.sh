# Portable copy of the recorded script (the original is kept next to it, unchanged).
# Changes: runs outside Git Bash on Windows, finds python3, creates the Docker network it needs.
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"; PY="$(command -v python3 >/dev/null && echo python3 || echo 'py -3')"
C=otel/opentelemetry-collector-contrib:0.159.0; mkdir -p o2
docker network create fixlab >/dev/null 2>&1 || true
R='receivers: {otlp: {protocols: {http: {endpoint: 0.0.0.0:4318}}}}'
S='extensions: []'
w(){ cat > o2/$1.yaml; }
w health <<E
$R
processors:
  filter/health:
    error_mode: ignore
    traces: {span: ['attributes["url.path"] == "/healthz"']}
exporters: {debug: {verbosity: normal}}
service: {pipelines: {traces: {receivers: [otlp], processors: [filter/health], exporters: [debug]}}}
E
w health2 <<E
$R
processors:
  filter/health:
    error_mode: ignore
    trace_conditions: ['span.attributes["url.path"] == "/healthz"']
exporters: {debug: {}}
service: {pipelines: {traces: {receivers: [otlp], processors: [filter/health], exporters: [debug]}}}
E
w ottl <<E
$R
processors:
  transform:
    error_mode: ignore
    trace_statements:
      - set(span.attributes["http.request.method"], span.attributes["http.method"]) where span.attributes["http.method"] != nil
      - delete_key(span.attributes, "http.method")
exporters: {debug: {verbosity: detailed}}
service: {pipelines: {traces: {receivers: [otlp], processors: [transform], exporters: [debug]}}}
E
w redact <<E
$R
processors:
  transform:
    error_mode: ignore
    trace_statements:
      - replace_all_patterns(span.attributes, "value", "[\\\\w.+-]+@[\\\\w-]+\\\\.[\\\\w.]+", "[email removed]")
      - delete_key(span.attributes, "user.ssn")
exporters: {debug: {verbosity: detailed}}
service: {pipelines: {traces: {receivers: [otlp], processors: [transform], exporters: [debug]}}}
E
w batch <<E
$R
exporters:
  otlphttp:
    endpoint: http://backend:4318
    sending_queue:
      batch: {flush_timeout: 200ms, min_size: 8192, max_size: 10000, sizer: items}
service: {pipelines: {traces: {receivers: [otlp], exporters: [otlphttp]}}}
E
w batchold <<E
$R
processors: {batch: {}}
exporters: {debug: {}}
service: {pipelines: {traces: {receivers: [otlp], processors: [batch], exporters: [debug]}}}
E
w queue <<E
$R
exporters:
  otlphttp:
    endpoint: http://backend:4318
    sending_queue: {queue_size: 5, num_consumers: 1}
    retry_on_failure: {max_elapsed_time: 0s}
service:
  pipelines: {traces: {receivers: [otlp], exporters: [otlphttp]}}
E
$PY - <<'E'
import json
def sp(n,attrs,i):return {"traceId":f"{i:032x}","spanId":f"{i:016x}","name":n,"kind":2,"startTimeUnixNano":"1797709000000000000","endTimeUnixNano":"1797709000250000000","attributes":[{"key":k,"value":{"stringValue":v}} for k,v in attrs.items()]}
def w(f,s):json.dump({"resourceSpans":[{"resource":{"attributes":[{"key":"service.name","value":{"stringValue":"checkout"}}]},"scopeSpans":[{"spans":s}]}]},open('o2/'+f,'w'))
w('mix.json',[sp('GET /healthz',{"url.path":"/healthz"},i+1) for i in range(60)]+[sp('POST /pay',{"url.path":"/pay"},i+100) for i in range(40)])
w('one.json',[sp('POST /pay',{"http.method":"POST","url.path":"/pay","user.email":"pat@example.com","user.ssn":"000-00-0000","note":"receipt sent to pat@example.com"},7)])
E
send(){ docker run --rm --network fixlab -v "$W/o2:/d" --entrypoint sh curlimages/curl:latest -c "for i in \$(seq 1 $3); do curl -s -o /dev/null -w '%{http_code} ' -H 'Content-Type: application/json' --data-binary @/d/$2 http://$1:4318/v1/traces; done"; echo; }
up(){ docker rm -f c2 >/dev/null 2>&1; docker run -d --name c2 --network fixlab -v "$W/o2/$1.yaml:/etc/otelcol-contrib/config.yaml" $C >/dev/null; sleep 4; docker inspect c2 --format "$1 {{.State.Status}}"; }
met(){ docker run --rm --network container:c2 curlimages/curl:latest -s http://localhost:8888/metrics | grep -E "$1" | grep -v '^#' | sed -E 's/,?(otel_scope_[a-z_]+|service_[a-z_]+|server_[a-z]+|url_[a-z]+|server_address)="[^"]*"//g'; }
for h in health health2; do echo "== $h"; up $h; send c2 mix.json 1; sleep 1; met "receiver_accepted_spans|exporter_sent_spans|filter.*spans"; docker logs c2 2>&1 | grep -iE "warn|deprec|error" | cut -c1-220 | head -4; done
echo "== ottl"; up ottl; send c2 one.json 1; sleep 1; docker logs c2 2>&1 | sed -n '/ResourceSpans/,$p' | head -32
echo "== redact"; up redact; send c2 one.json 1; sleep 1; docker logs c2 2>&1 | grep -A8 "Attributes:" | tail -8
echo "== batch exporter"; docker run --rm -v "$W/o2/batch.yaml:/c.yaml" $C validate --config=/c.yaml; echo "valid exit $?"
echo "== batch processor log"; up batchold; docker logs c2 2>&1 | grep -iE "deprec|batch" | cut -c1-260 | head
echo "== queue"; up queue; send c2 one.json 12; sleep 1; met "queue|enqueue|send_failed|accepted|refused"; docker logs c2 2>&1 | grep -iE "queue|drop" | cut -c1-260 | head -3
docker rm -f c2 >/dev/null
