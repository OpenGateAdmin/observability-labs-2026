#!/bin/bash
# Runs the lab end to end and writes runs/result.json. Real measurements only.
set -u; cd "$(dirname "$0")"; mkdir -p runs; R=runs/log.txt; : > $R; rm -f data/alerts.jsonl
log(){ echo "$(date +%T) $*" | tee -a $R; }
P=donelab
fwfile(){ printf "services:\n  fw-b:\n    networks:\n      core: {}\n      site_b:\n        aliases: [%s]\n" "$FWALIAS" > fw.yml; }
up(){ fwfile; docker compose -f compose.yml -f fw.yml up -d --force-recreate "$@" >/dev/null 2>&1 || { echo UP FAILED; docker compose -f compose.yml -f fw.yml up -d 2>&1 | tail -3; exit 1; }; }
orders(){ # n orders from a site, print ok/fail counts
  docker exec $P-$1-1 python -c "
import urllib.request,json
ok=f=0
for i in range($2):
  try: urllib.request.urlopen('http://localhost:8080/order',timeout=10);ok+=1
  except Exception: f+=1
print(ok,f)"; }
health(){ docker exec $P-$1-1 python -c "import urllib.request;print(urllib.request.urlopen('http://localhost:8080/health').status)"; }
dirchk(){ docker exec $P-$1-1 python -c "
import socket
try: socket.create_connection(('directory',389),timeout=2).close();print('PASS')
except Exception as e: print('FAIL')"; }
check(){ for s in orders-a orders-b; do for d in db:5432 cache:6379 directory:389 payapi:8443; do
  h=${d%%:*}; p=${d##*:}; r=$(docker exec $P-$s-1 python -c "
import socket
try: socket.create_connection(('$h',$p),timeout=2).close(); print('PASS')
except socket.gaierror: print('FAIL name does not resolve')
except OSError: print('FAIL port closed')"); echo "$s $h:$p $r"; done; done; }
q(){ curl -s "http://localhost:19090/api/v1/query" --data-urlencode "query=$1"; }
targets(){ curl -s http://localhost:19090/api/v1/targets | python -c "import sys,json;print(len([t for t in json.load(sys.stdin)['data']['activeTargets']]))"; }
alerts(){ [ -f data/alerts.jsonl ] && cat data/alerts.jsonl || true; }

# ---------- BEFORE ----------
export MON=before FWRULES="389=$P-directory-1:389,8443=$P-payapi-1:8443" FWALIAS="db,directory,payapi"
docker compose -f compose.yml -f fw.yml down -v >/dev/null 2>&1; up; sleep 20
log "BEFORE: installed-style checks"
for s in orders-a orders-b; do log "$s running=$(docker inspect -f '{{.State.Running}}' $P-$s-1) health=$(health $s) directory=$(dirchk $s)"; done
log "BEFORE: 50 orders per site"; log "site-a ok/fail $(orders orders-a 50)"; log "site-b ok/fail $(orders orders-b 50)"
log "BEFORE: checker"; check | tee -a $R
log "BEFORE: monitoring targets $(targets)"
log "BEFORE: run failing traffic 2 min at site B, then stop payapi 2 min"
( for i in $(seq 1 24); do orders orders-b 10 >/dev/null; sleep 5; done ) &
sleep 120; T0=$(date +%s); docker exec $P-payapi-1 sh -c "touch /tmp/stop; pkill -f '^python /svc.py api'"; log "payapi stopped"
( for i in $(seq 1 24); do orders orders-a 10 >/dev/null; sleep 5; done ) ; wait
docker exec $P-payapi-1 rm -f /tmp/stop
log "BEFORE alerts received:"; alerts | tee -a $R; cp data/alerts.jsonl runs/alerts-before.jsonl 2>/dev/null || : > runs/alerts-before.jsonl
rm -f data/alerts.jsonl

# ---------- AFTER ----------
export MON=after FWRULES="389=$P-directory-1:389,8443=$P-payapi-1:8443,5432=$P-db-1:5432,6379=$P-cache-1:6379" FWALIAS="db,cache,directory,payapi"
docker compose -f compose.yml -f fw.yml down >/dev/null 2>&1; up; sleep 20
log "AFTER: checker"; check | tee -a $R
log "AFTER: 50 orders per site"; log "site-a ok/fail $(orders orders-a 50)"; log "site-b ok/fail $(orders orders-b 50)"
log "AFTER: monitoring targets $(targets)"
sleep 20; T0=$(date +%s); docker exec $P-payapi-1 sh -c "touch /tmp/stop; pkill -f '^python /svc.py api'"; log "payapi stopped at $T0"
( for i in $(seq 1 24); do orders orders-a 10 >/dev/null; orders orders-b 10 >/dev/null; sleep 5; done )
log "AFTER alerts received:"; alerts | tee -a $R; cp data/alerts.jsonl runs/alerts-after.jsonl
python -c "
import json;T0=$T0
a=[json.loads(l) for l in open('data/alerts.jsonl')]
f=[x for x in a if x['status']=='firing']
print('first alert after',round(min(x['t'] for x in f)-T0) if f else None,'s', sorted(set((x['receiver'],x['alert'],x['labels'].get('site','')) for x in f)))" | tee -a $R
docker exec $P-payapi-1 rm -f /tmp/stop
docker compose -f compose.yml -f fw.yml down -v >/dev/null 2>&1
log done
