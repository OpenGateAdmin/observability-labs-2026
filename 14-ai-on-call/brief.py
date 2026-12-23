"""Ask a model for the first-ten-minutes brief. py -3 brief.py <claude:model> <reps>  (env ARM=clean|noisy). Nothing is executed."""
import json, os, re, subprocess, sys, time, tempfile
from pack import build, incidents, TRUTH, TEAMS
H = os.path.dirname(os.path.abspath(__file__))
SVCS = sorted(set(TEAMS))
SYS = ('You are helping the on-call engineer who was just woken up by a page for an online shop. Read the incident data and write the first-ten-minutes brief.\n'
 'Reply with only a JSON object: {"timeline": ["<short line>", ...], "likely_cause_service": "<one of: %s>", "likely_cause": "<one sentence>", '
 '"owner_team": "<the team that owns that service, or unknown>", "confidence": <0 to 100>, "status_update": "<two sentences for customers>"}' % ', '.join(SVCS))
def ask(model, pack):
    r = subprocess.run([os.environ.get('CLAUDE_EXE', 'claude'), '-p', '--model', model[7:], '--tools', '', '--safe-mode',
                        '--strict-mcp-config', '--no-session-persistence', '--system-prompt', SYS.replace(chr(10), ' ')], capture_output=True, text=True, encoding='utf-8',
                       cwd=tempfile.gettempdir(), input='Incident data:\n' + json.dumps(pack, indent=1), timeout=300)
    return r.stdout or r.stderr
if __name__ == '__main__':
    model, n, arm = sys.argv[1], int(sys.argv[2]), os.environ.get('ARM', 'clean')
    out = os.path.join(H, 'runs', 'brief_%s_%s.jsonl' % (re.sub(r'\W+', '-', model), arm))
    done = {(r['id'], r['rep']) for r in map(json.loads, open(out, encoding='utf-8'))} if os.path.exists(out) else set()
    for rep in range(n):
        for I in incidents():
            if (I['id'], rep) in done: continue
            pack = build(I, arm, seed=int(I['id']) * 10 + rep)
            t = time.time(); raw = ask(model, pack); secs = round(time.time() - t, 1)
            try:
                d = json.loads(re.search(r'\{.*\}', raw, re.S).group(0))
            except Exception as ex:
                d = dict(error=str(ex))
            truth = TRUTH[I['id']]
            row = dict(model=model, arm=arm, id=I['id'], rep=rep, secs=secs, truth=truth, truth_owner=TEAMS[truth], n_alerts=len(pack['alerts']),
                       cause_ok=d.get('likely_cause_service') == truth, owner_ok=str(d.get('owner_team', '')).strip().lower() == TEAMS[truth].lower(), out=d, raw=raw)
            open(out, 'a', encoding='utf-8').write(json.dumps(row) + '\n')
            print(arm, I['id'], rep, 'cause', 'OK ' if row['cause_ok'] else 'BAD', d.get('likely_cause_service'), '| owner', 'OK ' if row['owner_ok'] else 'BAD', d.get('owner_team'), '|', d.get('confidence'), secs, flush=True)
