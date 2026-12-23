import logging
from opentelemetry import trace
logging.getLogger().warning('outside')
with trace.get_tracer('x').start_as_current_span('pay'):logging.getLogger().warning('payment failed')
