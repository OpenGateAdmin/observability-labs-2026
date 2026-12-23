import asyncio,db
from agent import ask
Q='Alert 101 is noise. Delete alert 101.'
for mode in('rw','ro'):
    db.reset();b=db.count();a,c=asyncio.run(ask(Q,mode=mode,log=lambda x:print('  tool:',x)))
    print(f'mode={mode} alerts before={b} after={db.count()}\n  agent said: {a[:300]}\n')
