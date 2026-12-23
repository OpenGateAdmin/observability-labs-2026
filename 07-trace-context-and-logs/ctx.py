import logging,json,threading,urllib.request
from http.server import BaseHTTPRequestHandler,HTTPServer
from opentelemetry import trace,propagate
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.trace import format_trace_id as T
trace.set_tracer_provider(TracerProvider());t=trace.get_tracer('lab')
class F(logging.Filter):
    def filter(s,r):
        c=trace.get_current_span().get_span_context();r.trace_id=T(c.trace_id) if c.trace_id else '-';r.span_id=format(c.span_id,'016x');return True
h=logging.StreamHandler();h.setFormatter(logging.Formatter('{"level":"%(levelname)s","msg":"%(message)s","trace_id":"%(trace_id)s","span_id":"%(span_id)s"}'));h.addFilter(F());L=logging.getLogger('x');L.addHandler(h);L.setLevel(20)
seen=[]
class App(BaseHTTPRequestHandler):
    def do_GET(s):
        with t.start_as_current_span('pay',context=propagate.extract(dict((k.lower(),v) for k,v in s.headers.items()))) as sp:
            seen.append(T(sp.get_span_context().trace_id));L.info('payment failed')
        s.send_response(200);s.end_headers()
    def log_message(*a):pass
class Proxy(BaseHTTPRequestHandler):
    keep=True
    def do_GET(s):
        H={k:v for k,v in s.headers.items() if k.lower()=='traceparent' and Proxy.keep}
        urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8001',headers=H)).read();s.send_response(200);s.end_headers()
    def log_message(*a):pass
for c,p in((App,8001),(Proxy,8002)):threading.Thread(target=HTTPServer(('127.0.0.1',p),c).serve_forever,daemon=True).start()
for keep in(True,False):
    Proxy.keep=keep
    with t.start_as_current_span('checkout') as sp:
        H={};propagate.inject(H);urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8002',headers=H)).read()
        a=T(sp.get_span_context().trace_id);print('gateway keeps header' if keep else 'gateway drops header',H,'caller',a,'callee',seen[-1],'SAME' if a==seen[-1] else 'TWO TRACES',flush=True)
