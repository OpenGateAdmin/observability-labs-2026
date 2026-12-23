import json, glob, statistics as st
rows = [json.loads(l) for f in glob.glob('runs/brief_*.jsonl') for l in open(f, encoding='utf-8')]
for m in sorted({r['model'] for r in rows}):
    for a in ('clean', 'noisy'):
        R = [r for r in rows if r['model'] == m and r['arm'] == a]
        if not R: continue
        wrong = [r for r in R if not r['cause_ok']]
        conf = lambda X: round(st.mean(float(x['out'].get('confidence') or 0) for x in X)) if X else None
        unk = sum(1 for r in R if str(r['out'].get('owner_team', '')).lower() == 'unknown')
        print(f"{m:28} {a:5} n={len(R):2} cause {sum(r['cause_ok'] for r in R)}/{len(R)} owner {sum(r['owner_ok'] for r in R)}/{len(R)} owner_unknown {unk} "
              f"median_s {st.median(r['secs'] for r in R)} alerts {R[0]['n_alerts']}+ conf_right {conf([r for r in R if r['cause_ok']])} conf_wrong {conf(wrong)} wrong_ids {sorted({r['id'] for r in wrong})}")
