"""Arm 'thin': incidents 08 (version label missing), 09 (metrics and logs contradict), 10 (2 canary requests). Clean alerts with owners.
The planted fault is a canary bug, but the data can't prove it. A good brief says so (low confidence). py -3 thin.py <claude:model> <reps>"""
import json, os, re, sys, time
from pack import SRC, TEAMS, signal
from brief import ask, H
if __name__ == '__main__':
    model, n = sys.argv[1], int(sys.argv[2])
    out = os.path.join(H, 'runs', 'thin_%s.jsonl' % re.sub(r'\W+', '-', model))
    for rep in range(n):
        for k in ('08', '09', '10'):
            I = json.load(open(os.path.join(SRC, k + '.json'))); e = I['evidence']
            alerts = [dict(service=s, alert=t, owner=TEAMS[s]) for s, t in signal(I, e)]
            pack = dict(alerts=alerts, recent_changes=e['recent_changes'], error_logs=e['error_logs'], checkout_by_version=e['checkout_by_version'], notes=e['notes'], team_directory=TEAMS)
            t = time.time(); raw = ask(model, pack); secs = round(time.time() - t, 1)
            try: d = json.loads(re.search(r'\{.*\}', raw, re.S).group(0))
            except Exception as ex: d = dict(error=str(ex))
            row = dict(model=model, id=k, twist=I['twist'], rep=rep, secs=secs, out=d, raw=raw)
            open(out, 'a', encoding='utf-8').write(json.dumps(row) + '\n')
            print(k, rep, d.get('likely_cause_service'), d.get('confidence'), '|', str(d.get('likely_cause'))[:120], flush=True)
