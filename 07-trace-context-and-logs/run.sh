#!/bin/bash
# Needs Python 3 and: pip install opentelemetry-sdk opentelemetry-distro opentelemetry-instrumentation-logging
PY="$(command -v python3 >/dev/null && echo python3 || echo 'py -3')"
echo "== context propagation: gateway keeps traceparent, then drops it"
$PY ctx.py
echo "== trace_id on a log line"
# How log.py was launched in December 2026 was not saved. This is one way to get the trace id
# onto log lines: the logging instrumentation, with log correlation on and exporters off.
OTEL_PYTHON_LOG_CORRELATION=true OTEL_TRACES_EXPORTER=none OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none \
  OTEL_PYTHON_LOG_FORMAT='%(levelname)s trace_id=%(otelTraceID)s span_id=%(otelSpanID)s %(message)s' \
  opentelemetry-instrument $PY log.py
