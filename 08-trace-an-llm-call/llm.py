import json,urllib.request,time,sys
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor,ConsoleSpanExporter
p=TracerProvider();p.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()));trace.set_tracer_provider(p);t=trace.get_tracer('lab')
m='llama3.2:3b';q='In one sentence, what does an SLO do?'
with t.start_as_current_span(f'chat {m}') as s:
    s.set_attribute('gen_ai.operation.name','chat');s.set_attribute('gen_ai.provider.name','ollama');s.set_attribute('gen_ai.request.model',m)
    r=json.load(urllib.request.urlopen(urllib.request.Request('http://host.docker.internal:11434/api/chat',data=json.dumps({'model':m,'stream':False,'messages':[{'role':'user','content':q}]}).encode(),headers={'Content-Type':'application/json'}),timeout=300))
    s.set_attribute('gen_ai.usage.input_tokens',r['prompt_eval_count']);s.set_attribute('gen_ai.usage.output_tokens',r['eval_count']);s.set_attribute('gen_ai.response.finish_reasons',[r.get('done_reason','stop')])
    print('load s',r['load_duration']/1e9,'prompt s',r['prompt_eval_duration']/1e9,'generate s',r['eval_duration']/1e9)
print(r['message']['content'])
