"""List the keys AI tools hold on one computer. Prints the NAMES of settings, never their values.
Use: python audit.py            (checks your own home folder)
     python audit.py <folder>   (checks another folder, such as the sample)"""
import json,re,sys
from pathlib import Path
home=Path(sys.argv[1] if len(sys.argv)>1 else Path.home())
PLACES=['.claude.json','.mcp.json','.cursor/mcp.json','.vscode/mcp.json','AppData/Roaming/Claude/claude_desktop_config.json','Library/Application Support/Claude/claude_desktop_config.json','.codeium/windsurf/mcp_config.json']
SECRET=re.compile(r'key|token|secret|password|auth|credential|connection',re.I)
rows=[]
for p in PLACES:
    f=home/p
    if not f.exists(): continue
    try:d=json.loads(f.read_text(encoding='utf8'))
    except Exception as e:print('could not read',p,type(e).__name__);continue
    groups=[d]+[x for x in (d.get('projects') or {}).values() if isinstance(x,dict)]
    for g in groups:
        for name,s in {**(g.get('mcpServers') or {}),**(g.get('servers') or {})}.items():
            hold={**(s.get('env') or {}),**(s.get('headers') or {})}
            keys=[k for k,v in hold.items() if SECRET.search(k)];plain=[k for k in keys if not re.match(r'^(Bearer )?\$\{',str(hold[k]))]
            rows.append((name,p.split('/')[-1],', '.join(keys) or 'none','YES' if plain else 'no'))
w=[max(len(str(r[i])) for r in rows+[('SERVER','FILE','KEYS IT HOLDS','PLAIN TEXT')]) for i in range(4)]
for r in [('SERVER','FILE','KEYS IT HOLDS','PLAIN TEXT')]+rows:print('  '.join(str(x).ljust(n) for x,n in zip(r,w)))
print(f'\n{len(rows)} connections, {sum(r[2]!="none" for r in rows)} hold a key, {sum(r[3]=="YES" for r in rows)} keep it in plain text')
