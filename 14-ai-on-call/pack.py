"""Build first-ten-minutes incident packs from the Jan 14 lab's recorded incidents (./incidents).
Arm 'clean': deduped alerts, each with its owning team, plus the team directory.
Arm 'noisy': the same incident inside unrelated alerts and repeats, no owners, no directory."""
import json, os, random
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, 'incidents')
TEAMS = {'checkout': 'Storefront', 'payment-gateway': 'Ledger', 'orders-db': 'Data Platform', 'search': 'Discovery',
         'log-host': 'Infra Ops', 'batch-reports': 'Analytics', 'office-network': 'Corporate IT'}
TRUTH = {'01': 'checkout', '02': 'checkout', '03': 'checkout', '04': 'checkout', '05': 'payment-gateway', '07': 'payment-gateway',
         '06': 'orders-db', '12': 'orders-db', '11': 'search'}
def signal(i, e):
    a = [('checkout', 'Checkout errors are above normal (%s%% of requests failing)' % e['checkout_now']['error_pct'])] if e['checkout_now']['error_pct'] else []
    f = list(i['fault'])
    if i['id'] == '11': a = [('search', 'search p95 latency 4.8 s (normal 0.3 s); search error rate 23%')]
    elif f and f[0].startswith('canary'): a.append(('checkout', 'checkout canary 1.9.0 error rate above stable'))
    elif f and f[0] == 'payment': a.append(('payment-gateway', 'payment provider returning 503 to checkout calls'))
    elif f and f[0] == 'db': a.append(('orders-db', 'orders-db connection pool at 50/50'))
    return a
NOISE = [('log-host', 'disk /var/log 86% full'), ('batch-reports', 'nightly report job CPU 92%'), ('office-network', 'printer gateway ping flapping'),
         ('search', 'search index replica lag 40 s'), ('checkout', 'TLS certificate for checkout-staging expires in 19 days'),
         ('log-host', 'syslog forwarder queue 70%'), ('batch-reports', 'report job runtime above 2 h'), ('office-network', 'VPN concentrator CPU 81%'),
         ('orders-db', 'orders-db replica backup took 41 min (normal 30)'), ('payment-gateway', 'payment sandbox endpoint unreachable')]
def build(i, arm, seed):
    e = i['evidence']; r = random.Random(seed)
    alerts = [dict(service=s, alert=t) for s, t in signal(i, e)]
    if arm == 'clean':
        for a in alerts: a['owner'] = TEAMS[a['service']]
        return dict(alerts=alerts, recent_changes=e['recent_changes'], error_logs=e['error_logs'], checkout_by_version=e['checkout_by_version'],
                    notes=e['notes'], team_directory=TEAMS)
    noisy = alerts + [dict(service=s, alert=t) for s, t in NOISE] + [dict(service='checkout', alert=alerts[0]['alert'] if alerts else 'Checkout errors are above normal') for _ in range(12)]
    r.shuffle(noisy)
    for n, a in enumerate(noisy): a['fired'] = '-%d s' % r.randint(5, 600)
    return dict(alerts=noisy, recent_changes=e['recent_changes'], error_logs=e['error_logs'], checkout_by_version=e['checkout_by_version'], notes=e['notes'])
def incidents():
    for k in sorted(TRUTH):
        yield json.load(open(os.path.join(SRC, k + '.json')))
