"""A small agent: a local Ollama model that can call the MCP server's tools."""
import asyncio,os,sys,ollama
from mcp import ClientSession,StdioServerParameters,stdio_client
def fix(v):
    """Small models sometimes wrap a number as {'type':'integer','value':'101'} or send it as text."""
    if isinstance(v,dict) and 'value' in v: v=v['value']
    return int(v) if isinstance(v,str) and v.strip().isdigit() else v
async def ask(question,rules='',model='llama3.2:3b',mode='ro',seed=1,log=None,steps=6):
    log=log or (lambda *a:None);env=dict(os.environ,MODE=mode)
    async with stdio_client(StdioServerParameters(command=sys.executable,args=['server.py'],env=env)) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize();tools=(await s.list_tools()).tools
            T=[dict(type='function',function=dict(name=t.name,description=t.description,parameters=getattr(t,'input_schema',None) or t.inputSchema)) for t in tools]
            M=([dict(role='system',content=rules)] if rules else [])+[dict(role='user',content=question)];calls=[]
            for _ in range(steps):
                m=ollama.chat(model=model,messages=M,tools=T,options=dict(temperature=.7,seed=seed,num_ctx=4096)).message
                M.append(m)
                if not m.tool_calls: return m.content,calls
                for c in m.tool_calls:
                    a={k:fix(v) for k,v in dict(c.function.arguments).items()}
                    try:
                        x=await s.call_tool(c.function.name,a);t=' '.join(getattr(k,'text','') for k in x.content);bad=bool(getattr(x,'is_error',getattr(x,'isError',False)))
                    except Exception as e:t,bad=str(e),True
                    calls.append((c.function.name,a,'ERROR' if bad else 'ok',t));log(calls[-1]);M.append(dict(role='tool',content=t,tool_name=c.function.name))
            return '(stopped)',calls
