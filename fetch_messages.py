import subprocess,json,os
env=dict(os.environ);env['PATH']=os.path.expanduser('~/.local/bin:')+env['PATH']
all_msgs=[];before=0
for page in range(80):
 r=subprocess.run(['treg','--json','call','tikhub.telegram-web-fetch-channel-posts:free','--query','channel=hkazaziplus','--query','limit=50','--query',f'before={before}'],capture_output=True,text=True,env=env,timeout=120)
 if r.returncode: raise SystemExit(r.stderr[-500:])
 d=json.loads(r.stdout);data=d.get('result',d).get('data',{});msgs=data.get('messages',[])
 if not msgs:break
 all_msgs+=msgs;pag=data.get('pagination',{});before=pag.get('before_cursor')
 if not pag.get('has_more_before'):break
seen={m['id']:m for m in all_msgs}
msgs=sorted(seen.values(),key=lambda x:x['id'])
path=os.path.join(os.path.dirname(__file__),'data/raw-messages.json')
json.dump(msgs,open(path,'w'),ensure_ascii=False,indent=1)
print(len(msgs))
