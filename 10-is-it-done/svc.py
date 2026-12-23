"""Tiny stand-in services for the 'is it done?' lab. One file, role picked by argv.
  app <site>      orders service: /health (shallow, always 200), /order (needs db, cache, directory, payapi), /metrics
  api             payment API stand-in on 8443: /pay
  fw <rules>      site firewall: forwards listed ports to real hosts, e.g. 389=directory:389,8443=payapi:8443
  hook            alert receiver: logs which receiver got which alert to /data/alerts.jsonl
All synthetic. No real customers, hosts or data.
"""
import sys, socket, threading, json, time, http.server, socketserver

def can(host, port, t=1.5):
    if host == 'payapi':  # a real request, not just an open port
        try:
            import urllib.request; urllib.request.urlopen(f'http://payapi:{port}/pay', timeout=t); return 'ok'
        except socket.gaierror: return 'name'
        except Exception: return 'service'
    try:
        socket.create_connection((host, port), timeout=t).close(); return 'ok'
    except socket.gaierror:
        return 'name'
    except OSError:
        return 'port'

DEPS = [('db', 5432), ('cache', 6379), ('directory', 389), ('payapi', 8443)]

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype='application/json'):
        b = body.encode(); self.send_response(code); self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

def app(site):
    stats = {'ok': 0, 'fail': 0}
    class A(H):
        def do_GET(self):
            if self.path == '/health':
                return self.send(200, '{"status":"UP"}')
            if self.path == '/order':
                bad = [f'{h}:{p}:{r}' for h, p in DEPS if (r := can(h, p)) != 'ok']
                stats['fail' if bad else 'ok'] += 1
                return self.send(500 if bad else 200, json.dumps({'ok': not bad, 'failed': bad}))
            if self.path == '/metrics':
                m = [f'orders_requests_total{{site="{site}",result="ok"}} {stats["ok"]}',
                     f'orders_requests_total{{site="{site}",result="fail"}} {stats["fail"]}']
                for h, p in DEPS:
                    m.append(f'orders_dependency_up{{site="{site}",dep="{h}"}} {1 if can(h, p, .8) == "ok" else 0}')
                return self.send(200, '\n'.join(m) + '\n', 'text/plain')
            self.send(404, '{}')
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer(('', 8080), A).serve_forever()

def api():
    class P(H):
        def do_GET(self): self.send(200, '{"paid":true}')
    socketserver.ThreadingTCPServer(('', 8443), P).serve_forever()

def pipe(a, b):
    try:
        while (d := a.recv(65536)): b.sendall(d)
    except OSError: pass
    finally:
        for s in (a, b):
            try: s.close()
            except OSError: pass

def fw(rules):
    def serve(lp, th, tp):
        s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('', lp)); s.listen(64)
        while True:
            c, _ = s.accept()
            try: u = socket.create_connection((th, tp), timeout=3)
            except OSError: c.close(); continue
            threading.Thread(target=pipe, args=(c, u), daemon=True).start()
            threading.Thread(target=pipe, args=(u, c), daemon=True).start()
    for r in rules.split(','):
        lp, tgt = r.split('='); th, tp = tgt.split(':')
        threading.Thread(target=serve, args=(int(lp), th, int(tp)), daemon=True).start()
    while True: time.sleep(3600)

def hook():
    class K(H):
        def do_POST(self):
            n = int(self.headers.get('Content-Length', 0)); d = json.loads(self.rfile.read(n) or b'{}')
            for a in d.get('alerts', []):
                rec = {'t': time.time(), 'receiver': d.get('receiver'), 'status': a.get('status'),
                       'alert': a['labels'].get('alertname'), 'labels': a['labels']}
                open('/data/alerts.jsonl', 'a').write(json.dumps(rec) + '\n')
            self.send(200, '{}')
    socketserver.ThreadingTCPServer(('', 9095), K).serve_forever()

if __name__ == '__main__':
    r = sys.argv[1]
    {'app': lambda: app(sys.argv[2]), 'api': api, 'fw': lambda: fw(sys.argv[2]), 'hook': hook}[r]()
