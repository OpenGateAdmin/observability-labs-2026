"""Routine work on a small local model: sort 40 made-up alerts to the right team."""
import ollama,time,json
D={'network':['Switch sw-14 port 7 is down','Packet loss above 4% between two offices','VPN tunnel dropped','Router bgp neighbor lost','Wi-Fi access point offline on floor 2','Firewall dropping traffic on port 443','DNS lookups timing out','Link to the internet provider is flapping','High latency on the WAN link','Switch fan failure'],
'database':['SQL query running for 40 minutes','Replication lag is 12 minutes','Deadlocks on the orders table','Database connection pool is full','Backup of the customer database failed','Table index is corrupted','Transaction log is full','Postgres is refusing new connections','Slow queries on the reports table','Database failover started'],
'security':['50 failed logins for one account','Malware found on a laptop','Login from a new country for an admin','Password file was read by an unknown process','Phishing email reported by staff','Antivirus turned off on a server','New admin account was created overnight','Security certificate was revoked','API key found in public code','Account locked after too many wrong passwords'],
'storage':['Disk C is 95% full','File share is out of space','Storage array lost a drive','SAN controller is offline','RAID rebuild has started','Log folder filled the disk','Backup drive is full','Disk read errors on volume 3','NAS is read-only after a fault','Less than 2 GB free on the data volume']}
A=[(m,t) for t,v in D.items() for m in v];out={}
for model in('llama3.2:3b','mistral:7b-instruct'):
    ollama.chat(model=model,messages=[dict(role='user',content='hi')]);ok=0;t0=time.time();ti=to=0;bad=[]
    for m,t in A:
        r=ollama.chat(model=model,messages=[dict(role='user',content=f'Which team should get this alert? Answer with one word: network, database, security or storage.\nAlert: {m}')],options=dict(temperature=0,num_predict=8));x=r.message.content.lower();g=next((k for k in D if k in x),x.strip());ok+=g==t;g!=t and bad.append((m,t,g));ti+=r.prompt_eval_count or 0;to+=r.eval_count or 0
    out[model]=dict(right=ok,of=len(A),seconds=round(time.time()-t0,1),tokens_in=ti,tokens_out=to,missed=bad);print(model,out[model],flush=True)
json.dump(out,open('lab5-results.json','w'),indent=1)
