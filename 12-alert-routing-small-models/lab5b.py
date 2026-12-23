"""Same 40 alerts, clearer instructions: one line on what each team owns, and the alert first."""
import ollama,time,json,re
src=open('lab5.py').read();exec(src[src.index('D={'):src.index("for model in")])
P='''You route IT alerts to one team.
network: switches, routers, Wi-Fi, VPN, firewalls, DNS, internet links
database: SQL, queries, replication, tables, transaction logs, database backups
storage: disks, volumes, RAID, SAN, NAS, file shares, free space
security: logins, passwords, accounts, malware, phishing, leaked keys
Alert: {}
Answer with the team name only.'''
for model in('llama3.2:3b','mistral:7b-instruct'):
    ollama.chat(model=model,messages=[dict(role='user',content='hi')]);ok=0;t0=time.time();ti=to=0;bad=[]
    for m,t in A:
        r=ollama.chat(model=model,messages=[dict(role='user',content=P.format(m))],options=dict(temperature=0,num_predict=8));x=r.message.content.lower();g=next((k for k in D if k in x),x.strip());ok+=g==t;g!=t and bad.append((m,t,g));ti+=r.prompt_eval_count or 0;to+=r.eval_count or 0
    out[model]=dict(right=ok,of=len(A),seconds=round(time.time()-t0,1),tokens_in=ti,tokens_out=to,missed=bad);print(model,out[model],flush=True)
json.dump(out,open('lab5b-results.json','w'),indent=1)
open('alerts.txt','w').write('\n'.join(f'{i+1}. {m}' for i,(m,_) in enumerate(A)));json.dump([t for _,t in A],open('answers.json','w'))
