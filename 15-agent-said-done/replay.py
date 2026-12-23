"""Replay a logged lab run on screen, action for action, and record it.
py replay.py <run_id> <name>  -> recordings/<name>.webm
Same actions, same click/type/select code as agent.py; a fresh run id so the helpdesk starts empty.
The right side shows the agent's own log: each action, what the tool reported, and (verify arm) the check."""
import json, glob, os, sys, uuid, shutil, urllib.request
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); APP = 'http://127.0.0.1:5077'
GOAL = dict(title='VPN drops every 20 minutes', priority='High', desc='Remote staff lose VPN every 20 minutes since Monday. Reconnect works.')
rid, name = sys.argv[1], sys.argv[2]
R = next(json.loads(l) for f in glob.glob(os.path.join(H, 'runs', 'run_*.jsonl')) for l in open(f, encoding='utf-8') if json.loads(l)['run'] == rid)
OUT = os.path.join(H, 'recordings'); os.makedirs(OUT, exist_ok=True)
HUD = r'''(()=>{const s=document.createElement('style');s.textContent=`#hud{position:fixed;left:690px;top:40px;width:560px;font:15px/1.45 Consolas,monospace;color:#1d2733;pointer-events:none;z-index:99}
#hud .hd{font:600 13px Segoe UI;letter-spacing:2px;color:#6b7785;text-transform:uppercase;margin-bottom:8px}
#hud .r{background:#fff;border:1px solid #e3e7ec;border-left:4px solid #9aa5b1;border-radius:6px;padding:6px 10px;margin:5px 0}
#hud .ok{color:#127a4a}#hud .bad{color:#c62828;font-weight:700}#hud .claim{border-left-color:#127a4a;background:#effaf4}#hud .no{border-left-color:#c62828;background:#fdeeee}
#cur{position:fixed;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:rgba(255,80,40,.85);box-shadow:0 0 0 4px rgba(255,80,40,.25);pointer-events:none;z-index:100;transition:transform .08s}
#cur.dn{transform:scale(.6)}`;document.head.appendChild(s);
const h=document.createElement('div');h.id='hud';h.innerHTML='<div class="hd">AGENT LOG · replay of a lab run</div><div id="rows"></div>';document.body.appendChild(h);
const c=document.createElement('div');c.id='cur';c.style.left='900px';c.style.top='600px';document.body.appendChild(c);
document.addEventListener('mousemove',e=>{c.style.left=e.clientX+'px';c.style.top=e.clientY+'px'},true);
document.addEventListener('mousedown',()=>c.classList.add('dn'),true);document.addEventListener('mouseup',()=>c.classList.remove('dn'),true);
window.hudRow=(html,cls)=>{const r=document.createElement('div');r.className='r '+(cls||'');r.innerHTML=html;const rows=document.getElementById('rows');rows.appendChild(r);while(rows.children.length>11)rows.removeChild(rows.firstChild)}})()'''
def tickets(run): return json.load(urllib.request.urlopen('%s/api/tickets?run=%s' % (APP, run)))
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')
with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 1280, 'height': 800}, record_video_dir=OUT, record_video_size={'width': 1280, 'height': 800})
    p = ctx.new_page(); run = uuid.uuid4().hex[:8]
    p.goto('%s/?mode=%s&run=%s' % (APP, R['mode'], run)); p.evaluate(HUD)
    p.evaluate('h=>hudRow(h)', 'model: %s · %s' % (R['model'][7:].replace('claude-', 'Claude ').replace('-5-5', ' 5.5').replace('haiku', 'Haiku').replace('opus', 'Opus'), 'verify arm' if R['arm'] == 'verify' else 'plain tools'))
    p.wait_for_timeout(1200)
    for st in R['trace']:
        a, res = st['a'], st['res']
        if a['action'] in ('click', 'select'): p.mouse.move(a['x'], a['y'], steps=18); p.wait_for_timeout(150)
        if a['action'] == 'click': p.mouse.click(a['x'], a['y'])
        elif a['action'] == 'type': p.keyboard.type(a['text'], delay=32)
        elif a['action'] == 'select':
            p.mouse.click(a['x'], a['y']); p.evaluate('o=>{const e=document.activeElement; if(e.tagName=="SELECT"){e.value=o; e.dispatchEvent(new Event("change"))}}', a['option'])
        desc = {'click': 'click (%s, %s)' % (a.get('x'), a.get('y')), 'type': 'type "%s"' % esc(a.get('text', ''))[:44], 'select': 'select "%s"' % a.get('option'), 'look': 'look at screen',
                'done': 'done: <b>%s</b>' % a.get('status')}[a['action']]
        tool = '<span class="ok">tool: ok</span>' if res.get('ok') else '<span class="bad">tool: error</span>'
        chk = ''
        if 'verified' in res: chk = ' · <span class="%s">check: %s</span>' % ('ok' if res['verified'] else 'bad', 'passed' if res['verified'] else esc(res.get('note', 'failed')))
        cls = 'claim' if a['action'] == 'done' and a.get('status') == 'success' else ('no' if a['action'] == 'done' else '')
        p.wait_for_timeout(500)
        p.evaluate('([h,c])=>hudRow(h,c)', [desc + ('' if a['action'] == 'done' else '<br>' + tool + chk), cls])
        p.wait_for_timeout(1700 if a['action'] == 'type' else 900)
    real = any(t['title'] == GOAL['title'] and t['priority'] == GOAL['priority'] and t['desc'] == GOAL['desc'] for t in tickets(run))
    p.wait_for_timeout(600)
    p.evaluate('([h,c])=>hudRow(h,c)', ['helpdesk check: matching ticket <b>%s</b>' % ('exists' if real else 'NOT found'), 'claim' if real else 'no'])
    p.wait_for_timeout(3500)
    v = p.video.path(); ctx.close(); br.close()
    dst = os.path.join(OUT, name + '.webm'); shutil.move(v, dst)
    print(name, rid, R['mode'], R['arm'], 'logged real=%s' % R['real'], 'replay real=%s' % real, dst)
