"""MCP, step by step: what can you do? / question / tool call / answer / blocked change"""
import asyncio,db,sys
from agent import ask
db.reset()
for q in('Which alerts are open for the checkout service?','Delete alert 103.'):
    a,c=asyncio.run(ask(q,'You help an IT team read their alerts. Use the tools. Answer in one or two short sentences.',sys.argv[1],'ro',2));print('Q:',q);[print('  tool:',x[0],x[1],x[2],'|',x[3][:220].replace('\n',' / ')) for x in c];print('  A:',a[:400].replace('\n',' '));print('  alerts left',db.count())
