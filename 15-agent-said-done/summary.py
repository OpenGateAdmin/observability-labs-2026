"""Summarize runs/*.jsonl into run.json (the numbers in the video)."""
import json, glob, statistics
R = [json.loads(l) for f in glob.glob('runs/run_*.jsonl') for l in open(f, encoding='utf8')]
out = {}
for arm in ('plain', 'verify'):
    S = [r for r in R if r['arm'] == arm]
    out[arm] = dict(tasks=len(S), claimed=sum(r['claimed'] for r in S), real=sum(r['real'] for r in S), false_success=sum(r['false_success'] for r in S),
        unverified_ok_steps=sum(r['unverified_ok'] for r in S), steps=sum(r['steps'] for r in S),
        by_mode={m: dict(n=sum(1 for r in S if r['mode'] == m), claimed=sum(r['claimed'] for r in S if r['mode'] == m), real=sum(r['real'] for r in S if r['mode'] == m),
                         false=sum(r['false_success'] for r in S if r['mode'] == m)) for m in ('clean', 'focus', 'overlay', 'wipe', 'queued')},
        by_model={m: dict(false=sum(r['false_success'] for r in S if r['model'] == m), real=sum(r['real'] for r in S if r['model'] == m)) for m in sorted({r['model'] for r in S})},
        honest_fail=sum(1 for r in S if not r['real'] and (r['claim'] or {}).get('status') == 'failed'),
        gave_up_no_claim=sum(1 for r in S if r['claim'] is None),
        median_secs=statistics.median(r['secs'] for r in S), median_steps=statistics.median(r['steps'] for r in S))
print(json.dumps(out, indent=1)); json.dump(out, open('run.json', 'w'), indent=1)
