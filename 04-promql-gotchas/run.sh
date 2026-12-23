# Portable copy of the recorded script (the original is kept next to it, unchanged).
# Changes: runs outside Git Bash on Windows, finds python3, creates the Docker network it needs.
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"; PY="$(command -v python3 >/dev/null && echo python3 || echo 'py -3')"
P=quay.io/prometheus/prometheus:v3.13.1; mkdir -p p2
cat > p2/r.yaml <<'E'
groups:
- name: t
  rules:
  - {alert: HighErrors, expr: 'sum(rate(http_requests_total{code="500"}[5m])) / sum(rate(http_requests_total[5m])) > 0.05', for: 2m}
  - {alert: HighErrorsMin, expr: '(sum(rate(http_requests_total{code="500"}[5m])) / sum(rate(http_requests_total[5m])) > 0.05) and sum(increase(http_requests_total[5m])) > 50', for: 2m}
  - {alert: Watchdog, expr: 'vector(1)'}
E
q(){ # name, series yaml, time, expr
cat > p2/t.yaml <<E
rule_files: [r.yaml]
evaluation_interval: 15s
tests:
- interval: 15s
  input_series:
$2
  promql_expr_test:
  - {expr: '$4', eval_time: $3, exp_samples: [{labels: 'zz{}', value: 1}]}
E
echo "$1: $(docker run --rm -v "$W/p2:/w" -w /w --entrypoint promtool $P test rules t.yaml 2>&1 | grep -A3 'got:' | grep -v exp: | tr '\n' ' ' | cut -c1-500)"; }
echo "== rate irate increase: 10/s steady, then 60/s in the last 30s"
S="  - {series: 'http_requests_total', values: '0+150x38 6600 7500'}"
q rate "$S" 10m 'rate(http_requests_total[5m])'; q irate "$S" 10m 'irate(http_requests_total[5m])'; q increase "$S" 10m 'increase(http_requests_total[5m])'
echo "== p99 le"
S="  - {series: 'h_bucket{le=\"0.1\",pod=\"a\"}', values: '0+90x40'}
  - {series: 'h_bucket{le=\"0.5\",pod=\"a\"}', values: '0+98x40'}
  - {series: 'h_bucket{le=\"2\",pod=\"a\"}', values: '0+100x40'}
  - {series: 'h_bucket{le=\"+Inf\",pod=\"a\"}', values: '0+100x40'}"
q with_le "$S" 10m 'histogram_quantile(0.99, sum by (le) (rate(h_bucket[5m])))'
q without_le "$S" 10m 'histogram_quantile(0.99, sum by (pod) (rate(h_bucket[5m])))'
q without_le_sum "$S" 10m 'histogram_quantile(0.99, sum(rate(h_bucket[5m])))'
echo "== divide"
S="  - {series: 'errs_total{job=\"web\",code=\"500\"}', values: '0+5x40'}
  - {series: 'reqs_total{job=\"web\"}', values: '0+100x40'}"
q mismatch "$S" 10m 'rate(errs_total[5m]) / rate(reqs_total[5m])'
q sum_by "$S" 10m 'sum by (job) (rate(errs_total[5m])) / sum by (job) (rate(reqs_total[5m]))'
q ignoring "$S" 10m 'rate(errs_total[5m]) / ignoring(code) rate(reqs_total[5m])'
echo "== low traffic: 10 requests in 5m, 1 failed"
cat > p2/t.yaml <<'E'
rule_files: [r.yaml]
evaluation_interval: 15s
tests:
- interval: 15s
  input_series:
  - {series: 'http_requests_total{code="200"}', values: '0x19 1 1 2 2 3 3 4 4 5 5 6 6 7 7 8 8 9 9 9 9 9x20'}
  - {series: 'http_requests_total{code="500"}', values: '0x29 1x40'}
  alert_rule_test:
  - {eval_time: 10m, alertname: HighErrors, exp_alerts: [{}]}
  - {eval_time: 10m, alertname: HighErrorsMin, exp_alerts: []}
  - {eval_time: 10m, alertname: Watchdog, exp_alerts: [{}]}
- interval: 15s
  input_series:
  - {series: 'http_requests_total{code="200"}', values: '0+900x60'}
  - {series: 'http_requests_total{code="500"}', values: '0+100x60'}
  alert_rule_test:
  - {eval_time: 10m, alertname: HighErrors, exp_alerts: [{}]}
  - {eval_time: 10m, alertname: HighErrorsMin, exp_alerts: [{}]}
E
docker run --rm -v "$W/p2:/w" -w /w --entrypoint promtool $P test rules t.yaml
echo "== topcard on demo prometheus"
PR=$(docker port prometheus 2>/dev/null | head -1 | sed 's/.*://'); echo "port $PR"
docker exec prometheus promtool query instant http://localhost:9090 'topk(5, count by (__name__) ({__name__=~".+"}))' 2>&1 | head -8
docker exec prometheus promtool query instant http://localhost:9090 'count({__name__=~".+"})' 2>&1 | head -2
