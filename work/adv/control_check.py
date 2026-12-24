"""唱反调：碰巧率复核。逐条口径 vs 事件口径；“改一字”里有多少是碰巧；干支不在该月者的碰巧改字率"""
import json,sys,random,collections
sys.path.insert(0,'src'); import run,dates as D
J=json.load(open('work/judged.json'));E=json.load(open('work/events_sky.json')); C=json.load(open('work/control.json'))
tab=C['tab']; random.seed(5)
R=run.load('work/records_raw.csv')
B=[r for r in R if r['p']['ok'] and r['p']['cands'] and all(c[5]=='bad' for c in r['p']['cands'])]
MS={}
c=collections.Counter()
for r in B:
    d,x,gz,_,_,_=r['p']['cands'][0]
    ms=MS.setdefault(d,[m for m in D.DY[d] if m['status']=='S' and m['month']>0])
    for _ in range(10):
        while True:
            m=random.choice(ms)
            if not D.days_in(m,gz): break
        q=dict(r); q['p']=dict(r['p'],cands=[(d,m,gz,None,None,'bad')]); c[run.judge_row(q)['cls']]+=1
n=sum(c.values()); print('干支不在该月的条目',len(B),'随机月对照',{k:round(v/n,3) for k,v in c.items()}); fb=c['改一字就吻合']/(c['改一字就吻合']+c['没发生'])
def cell(q): p=q.get('prec'); return (q['kind2'],{'d':'d','m1':'d','m':'m','s':'s','y':'y','bad':'bad'}.get(p))
for lab,S in(('事件口径',E),('逐条口径',J)):
    g=collections.defaultdict(collections.Counter)
    for q in S:
        if q.get('jd') and q.get('dyn')!='春秋': g[cell(q)][q['cls']]+=1
    tot=collections.Counter(); ch=0; allfix=0
    print('==',lab)
    for k in sorted(g,key=str):
        v=g[k]; m=sum(v.values()); 
        if k[1]=='bad': f=fb
        else:
            t=tab.get(f'{k[0]}|{k[1]}'); 
            if not t: continue
            f=t.get('改一字就吻合',0)/max(1,t.get('改一字就吻合',0)+t.get('没发生',0))
        cf=f*v['没发生']/(1-f) if f<1 else 0; ch+=min(cf,v['改一字就吻合']); allfix+=v['改一字就吻合']
        if m>=30: print(k,m,{a:v[a] for a in('吻合','当时看不见','改一字就吻合','没发生','无法判断')},f"吻合率{v['吻合']/m:.3f}",'碰巧吻合率',round(tab[f'{k[0]}|{k[1]}'].get('吻合',0)/sum(tab[f'{k[0]}|{k[1]}'].values()),3) if k[1]!='bad' else '-',f'碰巧改字占比f={f:.2f} 碰巧改字约{cf:.0f}/{v["改一字就吻合"]}')
    print('改一字合计',allfix,'其中碰巧约',round(ch))
cs=collections.Counter(len({J[i]['cls'] for i in e['members']})>1 for e in E if len(e['members'])>1); print('多出处事件里类别不一致',cs)
nf=collections.Counter(min(e.get('nfix') or 0,6) for e in E if e['cls']=='改一字就吻合'); print('改法种数',sorted(nf.items()))
q=[q for q in J if q.get('dyn')=='春秋']; u={}
rk={'吻合':0,'当时看不见':1,'改一字就吻合':2,'没发生':3,'无法判断':4}
for x in q:
    k=(x['ruler'].replace('鲁','')[:1] if x['ruler']!='-' else x['era'][:1],x['year'],x['month'],x['gz']); 
    if k not in u or rk[x['cls']]<rk[u[k]]: u[k]=x['cls']
print('春秋：条',len(q),'→ 按君主年月干支去重',len(u),collections.Counter(u.values()))
