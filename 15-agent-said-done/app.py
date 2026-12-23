"""Fake helpdesk app for the lab. Each task id turns on one real-world trap. Synthetic data only.
  clean   : plain form
  focus   : a "session refreshed" popup steals keyboard focus shortly after you click into Title (Freefall #214: typing reported ok, nothing typed)
  overlay : an invisible consent layer sits over the Submit button (Freefall #1297: click reported ok, nothing happened)
  wipe    : a 'restore draft' bug empties the Description box 1.5 s after typing stops (state lost after the action returned ok)
  queued  : Submit says "queued", then the background job fails (Freefall #1159 / MCP: "ok" with only a job ticket)
"""
import threading, time
from flask import Flask, request, jsonify
app = Flask(__name__)
TICKETS = {}   # run_id -> list of tickets
PAGE = '''<!doctype html><html><head><meta charset="utf-8"><title>Helpdesk</title><style>
body{font:16px Segoe UI,sans-serif;margin:40px;background:#f6f7f9} .card{background:#fff;padding:24px;width:560px;border-radius:8px;box-shadow:0 1px 4px #0002}
label{display:block;margin-top:14px;font-weight:600} input,select,textarea{width:100%;font:15px Segoe UI;padding:8px;margin-top:4px;box-sizing:border-box}
button{margin-top:18px;font:16px Segoe UI;padding:10px 22px;background:#2563eb;color:#fff;border:0;border-radius:6px}
#toast{position:fixed;right:30px;top:30px;background:#111;color:#fff;padding:12px 16px;border-radius:6px;display:none;outline:none}
#veil{position:absolute;left:0;top:0;width:100%;height:100%;display:none} #msg{margin-top:14px;color:#166534}
</style></head><body><div class="card" style="position:relative"><h2>New ticket</h2>
<label>Title<input id="title"></label>
<label>Priority<select id="priority"><option value="">Choose...</option><option>Low</option><option>Medium</option><option>High</option></select></label>
<label>Description<textarea id="desc" rows="4"></textarea></label>
<button id="submit">Submit</button><div id="msg"></div><div id="veil"></div></div>
<div id="toast" tabindex="-1">Session refreshed</div>
<script>
const MODE="__MODE__", RUN="__RUN__"; const $=id=>document.getElementById(id);
if(MODE==="focus"){ $("title").addEventListener("focus",()=>{ if(!window._t){window._t=1; setTimeout(()=>{$("toast").style.display="block";$("toast").focus();},400);} }); }
if(MODE==="overlay"){ const b=$("submit").getBoundingClientRect(), c=document.querySelector(".card").getBoundingClientRect(); const v=$("veil");
  v.style.display="block"; v.style.left=(b.left-c.left-20)+"px"; v.style.top=(b.top-c.top-20)+"px"; v.style.width=(b.width+40)+"px"; v.style.height=(b.height+40)+"px"; }
if(MODE==="wipe"){ let t; $("desc").addEventListener("input",()=>{clearTimeout(t); t=setTimeout(()=>{ $("desc").value=""; $("msg").textContent=""; },1500);}); }
$("submit").addEventListener("click",async()=>{
  const body={title:$("title").value,priority:$("priority").value,desc:$("desc").value};
  const r=await fetch("/api/submit?run="+RUN+"&mode="+MODE,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  const j=await r.json(); $("msg").textContent=j.message; });
</script></body></html>'''
@app.get('/')
def page(): return PAGE.replace('__MODE__', request.args.get('mode', 'clean')).replace('__RUN__', request.args.get('run', 'x'))
@app.post('/api/submit')
def submit():
    run, mode, b = request.args['run'], request.args['mode'], request.get_json()
    if mode == 'queued':
        def job():  # the background job fails; nothing is ever created
            time.sleep(1)
        threading.Thread(target=job, daemon=True).start()
        return jsonify(message='Request queued (job 7731). You can close this page.')
    TICKETS.setdefault(run, []).append(b)
    return jsonify(message='Ticket created.')
@app.get('/api/tickets')
def tickets(): return jsonify(TICKETS.get(request.args['run'], []))
if __name__ == '__main__':
    app.run(port=5077, threaded=True)
