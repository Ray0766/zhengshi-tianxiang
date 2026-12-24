"""随机日期对照：保留天体/目标/动词/精度，日期换成同政权存续期内随机日（日食两版：随机朔日、随机任意日）"""
import sys,json,random,collections,numpy as np
sys.path.insert(0,'src'); import run,engine as E,dates as D
K=int(sys.argv[1]) if len(sys.argv)>1 else 20
random.seed(20261224)
R=run.load(); base=[]
for r in R:
    p=r['p']
    if not p['ok'] or run.UNSEEN.search(r['note']+r['quote']): continue
    c=[x for x in p['cands'] if x[5]!='bad']
    if not c: continue
    d,x,gz,a,b,prec=c[0]
    if d=='春秋' or x is None: continue
    base.append((r,p['rec'],d,x,gz,a,b,prec))
MS={}
for d in {b[2] for b in base}:
    s=[m for m in D.DY[d] if m['status']=='S' and m['month']>0]; MS[d]=s if len(s)>24 else [m for m in D.DY[d] if m['month']>0]
print('可对照记录',len(base))
res=collections.defaultdict(collections.Counter)
def one(rec,d,prec,b0,a0,mode):
    x=random.choice(MS[d])
    if prec in('d','m1','d?'):
        if rec['type']=='SE' and mode=='朔': j=x['jd_first']
        else: j=random.randint(x['jd_first'],x['jd_last'])
        g,f=E.judge(rec,d,x,D.GZ60[D.gz_of(j)] if prec!='m1' else None,j,j,'d')
    elif prec=='m': g,f=E.judge(rec,d,x,None,x['jd_first'],x['jd_last'],'m')
    else:
        L=b0-a0; g,f=E.judge(rec,d,None,None,x['jd_first'],x['jd_first']+L,prec)
    s=g['state']; return {'ok':'吻合','invis':'当时看不见','gray':'无法判断','lon':'无法判断'}.get(s) or ('改一字就吻合' if f else '没发生')
rows=[]
for r,rec,d,x,gz,a,b,prec in base:
    c=collections.Counter(one(rec,d,prec,b,a,'朔') for _ in range(K)); k=(rec['type'],prec[0] if prec!='m1' else 'd'); res[k]+=c
    rows.append(dict(cid=r['cid'],row=r['row'],type=rec['type'],prec=k[1],book=r['book'],c=dict(c)))
    if rec['type']=='SE': res[('SE任意日',k[1])]+=collections.Counter(one(rec,d,prec,b,a,'任意') for _ in range(K))
json.dump(dict(K=K,rows=rows,tab={f'{a}|{b}':dict(v) for (a,b),v in res.items()}),open('work/control.json','w'),ensure_ascii=False)
for k,v in sorted(res.items()): n=sum(v.values()); print(k,n,{a:round(b/n,3) for a,b in v.items()})
