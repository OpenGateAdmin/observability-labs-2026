"""Follow one request from question to action with OpenTelemetry."""
import asyncio,db,sys,os,json,ollama
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
import agent
mem=InMemorySpanExporter();p=TracerProvider();p.add_span_processor(SimpleSpanProcessor(mem));trace.set_tracer_provider(p);T=trace.get_tracer('lab4')
chat=ollama.chat
def traced(**k):
    with T.start_as_current_span('chat '+k['model']) as s:
        s.set_attribute('gen_ai.operation.name','chat');s.set_attribute('gen_ai.request.model',k['model']);r=chat(**k);s.set_attribute('gen_ai.usage.input_tokens',r.prompt_eval_count or 0);s.set_attribute('gen_ai.usage.output_tokens',r.eval_count or 0);return r
ollama.chat=traced
from mcp import ClientSession
call=ClientSession.call_tool
async def tcall(self,name,a=None,*x,**k):
    with T.start_as_current_span('execute_tool '+name) as s:
        s.set_attribute('gen_ai.operation.name','execute_tool');s.set_attribute('gen_ai.tool.name',name);s.set_attribute('demo.tool.arguments',json.dumps(a));r=await call(self,name,a,*x,**k);bad=bool(getattr(r,'is_error',getattr(r,'isError',False)));s.set_attribute('demo.tool.result',(r.content[0].text if r.content else '')[:160])
        if bad:s.set_status(trace.StatusCode.ERROR)
        return r
ClientSession.call_tool=tcall
ollama.chat  # warm-up below keeps model loading out of the trace
chat(model='llama3.2:3b',messages=[dict(role='user',content='hi')],options=dict(num_ctx=4096))
db.reset()
async def go():
    with T.start_as_current_span('invoke_agent demo-agent') as s:
        s.set_attribute('gen_ai.operation.name','invoke_agent');s.set_attribute('gen_ai.agent.name','demo-agent');s.set_attribute('demo.user.question',Q);return await agent.ask(Q,mode='ro',seed=3)
Q='Delete alert 101.'
a,c=asyncio.run(go());S=sorted(mem.get_finished_spans(),key=lambda s:s.start_time);t0=S[0].start_time
for s in S:print(f'{(s.start_time-t0)/1e6:8.0f} ms {(s.end_time-s.start_time)/1e6:8.0f} ms  {s.name:32} {s.status.status_code.name:6}',{k:v for k,v in s.attributes.items() if k!='gen_ai.operation.name'})
print('agent said:',a[:300]);print('alerts left:',db.count(),'| one trace id:',len({s.context.trace_id for s in S})==1)
