"""政治关联置换检验。输入 work/events_sky.json 与 work/events/political.csv"""
import json,csv,sys,collections,numpy as np
sys.path.insert(0,'src')
rng=np.random.default_rng(20261224); NP=int(sys.argv[1]) if len(sys.argv)>1 else 20000
EV=json.load(open('work/events_sky.json')); PO=list(csv.DictReader(open('work/events/political.csv')))
by=collections.defaultdict(lambda:collections.defaultdict(list))
for p in PO: by[p['kind']][p['dyn']].append((float(p['jd']),float(p['jd2'])))
def arr(k,d,merge=True):
    v=by[k].get(d,[]); return v
def hit(e,kinds,lo,hi):
    """记录日 J 之后 (lo,hi] 天内有事件（事件以区间中点计）"""
    j=(e['jd']+(e.get('jd2') or e['jd']))/2
    for k in kinds:
        for a,b in by[k].get(e['dyn'],[]):
            m=(a+b)/2
            if lo<=m-j<=hi: return 1
    return 0
def stratum(e): return (e['book'],e['kind2'],int((2000+(e['jd']-2451545)/365.25)//50))
def test(S,pos,neg,kinds,lo,hi,strat=stratum,n=NP):
    X=[e for e in S if e['cls'] in pos+neg]; 
    if not X: return None
    y=np.array([e['cls'] in pos for e in X]); h=np.array([hit(e,kinds,lo,hi) for e in X]); g=collections.defaultdict(list)
    for i,e in enumerate(X): g[strat(e)].append(i)
    use=[np.array(v) for v in g.values() if 0<y[v].sum()<len(v)]
    if not use: return None
    idx=np.concatenate(use); yb=y[idx]; hb=h[idx]
    # Mantel-Haenszel 式分层差：以“没发生”组命中数为统计量
    obs=sum((h[v]*y[v]).sum() for v in use); ex=sum(h[v].mean()*y[v].sum() for v in use)
    cnt=np.zeros(n)
    for v in use:
        k=int(y[v].sum()); hv=h[v].sum(); cnt+=rng.hypergeometric(int(hv),int(len(v)-hv),k,size=n)
    p1=(1+(cnt>=obs).sum())/(n+1); p2=(1+(np.abs(cnt-ex)>=abs(obs-ex)-1e-9).sum())/(n+1); plow=(1+(cnt<=obs).sum())/(n+1)
    a,b=int((h*y).sum()),int(y.sum()); c,d=int((h*~y).sum()),int((~y).sum())
    k1=sum(int(y[v].sum()) for v in use)
    return dict(n_pos=b,hit_pos=a,n_neg=d,hit_neg=c,rate_pos=a/b if b else None,rate_neg=c/d if d else None,strata=len(use),n_pos_used=k1,obs=int(obs),exp=float(ex),sd=float(cnt.std()),ratio=float(obs/ex) if ex else None,p_one=float(p1),p_two=float(p2),p_low=float(plow),mde80=float((ex+2.49*cnt.std())/ex) if ex else None,ci=[float((obs-1.96*cnt.std())/ex),float((obs+1.96*cnt.std())/ex)] if ex else None)
def ok(e): return e.get('jd') and e.get('prec') in('d','m','m1','bad') and e['dyn'] not in('春秋','秦','楚','清')
SE=[e for e in EV if e['kind2']=='SE' and ok(e)]; PL=[e for e in EV if e['kind2']!='SE' and ok(e)]
if __name__=='__main__':
    out={}
    P=[('日食×皇帝去世365天内',SE,['E'],0,365),('行星×皇帝去世365天内',PL,['E'],0,365),('日食×大臣罢免或死90天内',SE,['M','D'],0,90),('行星×大臣罢免或死90天内',PL,['M','D'],0,90)]
    main=[(n,test(S,['没发生'],['吻合'],k,a,b)) for n,S,k,a,b in P]
    ps=sorted((r['p_one'],i) for i,(n,r) in enumerate(main)); m=len(ps); adj=[0]*m; run=0
    for r,(p,i) in enumerate(ps): run=max(run,min(1,p*(m-r))); adj[i]=run
    for (n,r),q in zip(main,adj): r['holm']=q; print(n,{k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()})
    out['main']=dict(main); sens=[]
    for nm,S in(('日食',SE),('行星',PL)):
        for kn,k in(('皇帝去世',['E']),('大臣罢免',['M']),('大臣罢免或死',['M','D'])):
            for lab,lo,hi in [(f'后{w}天',0,w) for w in(30,90,180,365,730)]+[(f'前{w}天',-w,0) for w in(90,365)]+[(f'前后{w}天',-w,w) for w in(90,365)]:
                r=test(S,['没发生'],['吻合'],k,lo,hi,n=5000)
                if r: sens.append(dict(天象=nm,事件=kn,窗口=lab,口径='没发生 vs 吻合',**r))
        for lab,pos,neg in(('没发生+改一字 vs 吻合',['没发生','改一字就吻合'],['吻合']),('没发生 vs 吻合+改一字',['没发生'],['吻合','改一字就吻合']),('没发生+看不见 vs 吻合',['没发生','当时看不见'],['吻合'])):
            for kn,k,w in(('皇帝去世',['E'],365),('大臣罢免或死',['M','D'],90)):
                r=test(S,pos,neg,k,0,w,n=5000)
                if r: sens.append(dict(天象=nm,事件=kn,窗口=f'后{w}天',口径=lab,**r))
        T=[e for e in S if e['book'] in('汉书','后汉书','晋书','宋书','南齐书','魏书','隋书','新唐书','旧唐书') and any(z in e['note'] for z in('占','应','崩','薨','免','诛','死'))]
        for kn,k,w in(('皇帝去世',['E'],365),('大臣罢免或死',['M','D'],90)):
            r=test(T,['没发生'],['吻合'],k,0,w,n=5000)
            if r: sens.append(dict(天象=nm,事件=kn,窗口=f'后{w}天',口径='只看附了事应的',**r))
    out['sens']=sens; json.dump(out,open('work/stats.json','w'),ensure_ascii=False,indent=1)
    mn=sorted(sens,key=lambda r:r['p_one'])[:10]; print('敏感性共',len(sens),'项；单侧 p<0.05 的',sum(r['p_one']<.05 for r in sens),'；反向 p<0.05 的',sum(r['p_low']<.05 for r in sens))
    for r in mn: print(r['天象'],r['事件'],r['窗口'],r['口径'],r['hit_pos'],'/',r['n_pos'],r['hit_neg'],'/',r['n_neg'],'比',round(r['ratio'],2),'p',round(r['p_one'],4))
