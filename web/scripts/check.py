"""核對文案與模型：part id 一致、欄位齊全、長度、預算"""
import json,glob,os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); man=json.load(open(R+'/public/models/manifest.json',encoding='utf8')); bad=0
simp='这个们说对时动车门问间长发电厂风机场护从舱体给让还过进远边线组织结构处理层级设备务导轨道总应变压装'
simp=set('这们说对时动车门问间长发电厂风机场护从舱给让还过进远边线组织构处层级设备务导轨总应变压装')-set('理')
def say(*a):
    global bad; bad+=1; print(' ',*a)
for c in [f'{t}{i:02d}' for i in range(1,14) for t in 'MD']+[f'K{i:02d}' for i in range(1,13)]+['E04','E05','E06','E09','E12']+[f'N{i:02d}' for i in range(1,13)]+['F04','F05','F06','F07','F10']+[f'R{i:02d}' for i in range(1,9)]:
    f=f'{R}/src/data/{c}.json'; m=man.get(c); print(c, end=' ')
    if not m: print('沒有模型'); continue
    n=sum(m.get(g,{}).get('inst_tris',0) for g in('ext','int','all')); d=sum(m.get(g,{}).get('draws',0) for g in('ext','int','all')); sz=sum(v['size']+v.get('inst',0) for v in m['files'].values()); print(f'三角 {n/1e6:.2f}M draw {d} {sz/1e6:.1f}MB', end='')
    if not os.path.exists(f): print('  缺 JSON'); continue
    j=json.load(open(f,encoding='utf8')); print(' ',j['name'],len(j['parts']),'項')
    a=[p['id'] for p in j['parts']]; b=m['parts']
    if set(b)-set(a): say('模型有、文案沒有:',set(b)-set(a))
    if set(a)-set(b): say('文案有、模型沒有:',set(a)-set(b))
    if len(a)!=len(set(a)): say('重複 id')
    for k in('name','tagline','summary','stats'):
        if not j.get(k): say('缺',k)
    if c[0] in 'DEFR' and (j.get('host')!=('N08' if c[0]=='R' else {'D':'M','E':'K','F':'N'}[c[0]]+c[1:]) or len(j.get('at',[]))!=3): say('host/at 有誤',j.get('host'),j.get('at'))
    for p in j['parts']:
        if not p.get('role') or not p.get('desc'): say(p['id'],'缺 role/desc')
        elif len(p['role'])>28 or not 34<=len(p['desc'])<=150: say(p['id'],'長度',len(p['role']),len(p['desc']))
    t=open(f,encoding='utf8').read(); s=set(t)&simp
    if s: say('疑似簡體字',''.join(s))
    if not {'hero','ex'}<={v['name'] for v in m['views']}: say('缺視角')
    for q in re.findall(r'不是[^。]{2,20}而是',t): say('句型',q)
print('問題',bad)
