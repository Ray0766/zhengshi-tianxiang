"""judged.json → 事件级去重 work/events_sky.json（同政权、同类、同天体、日期 ≤1 日；跨篇合并，篇内只合并同目标重出）"""
import json,sys,collections
sys.path.insert(0,'src'); import stars as S
RK={'吻合':0,'当时看不见':1,'改一字就吻合':2,'没发生':3,'无法判断':4}
TC={}
def tset(t):
    if t not in TC:
        z=S.resolve(t) if t else None
        TC[t]=(frozenset(z['stars']) if z and not z['poly'] else frozenset(), z['poly'] if z else None, frozenset(z['xiu']) if z else frozenset())
    return TC[t]
def same_t(a,b):
    if a==b: return True
    x,y=tset(a),tset(b)
    if x[1] or y[1]: return x[1]==y[1] and x[1] is not None
    return bool(x[0]&y[0])
def key(q):
    ty=q['kind2']
    if ty=='SE': return ('SE',)
    if ty=='PS': return ('PS',q['b1n'])
    if ty in('PP','MP'): return (ty,)+tuple(sorted([q['b1n'] or '',q['b2n'] or '']))
    return ('MULTI',)+tuple(sorted(q.get('bs') or []))
ST='甲乙丙丁戊己庚辛壬癸';BR='子丑寅卯辰巳午未申酉戌亥'
def near(a,b): return a!=b and len(a)==2 and len(b)==2 and a!='-' and b!='-' and (a[0]==b[0] or a[1]==b[1])
def build(J,out=None):
    for i,q in enumerate(J):
        q['id']=i
        if q.get('dyn')=='春秋': q['month_id']='cq'+q['ruler'].replace('鲁','')[:1]+q['year']+q['month']+q['gz']
    G=collections.defaultdict(list)
    for q in J:
        if q.get('jd') is None: G[('x',q['id'])].append([q]);continue
        k=(q.get('dyn'),)+key(q); grp=G[k]; hit=None
        for g in grp:
            for h in g:
                if q['path']==h['path'] and q['line']==h['line'] and q['target']==h['target'] and q['gz']==h['gz'] and q['month']==h['month'] and q['year']==h['year']: hit=g;break
                fine=q.get('prec') in('d','m1') and h.get('prec') in('d','m1')
                if fine: ok=abs(q['jd']-h['jd'])<=1
                elif q.get('prec')=='bad' or h.get('prec')=='bad': ok=q.get('prec')==h.get('prec') and q['month_id']==h['month_id'] and q['gz']==h['gz']
                else:
                    if (q.get('prec') in('s','y')) or (h.get('prec') in('s','y')): ok=q['jd']==h['jd'] and q.get('prec')==h.get('prec')
                    else: ok=q.get('month_id')==h.get('month_id') and (q['path']!=h['path'] or q['target']==h['target'])
                if not ok: continue
                if q['kind2']=='PS':
                    if q['path']==h['path']: ok=q['target']==h['target']
                    else: ok=same_t(q['target'],h['target'])
                if ok: hit=g;break
            if hit: break
        if hit is not None: hit.append(q)
        else: grp.append([q])
    # 变更 3h：同月、干支只差一字、出自不同篇，且一方成立一方不成立 → 异文，并为一件
    good=('吻合','当时看不见')
    for k,gs in list(G.items()):
        for g in list(gs):
            if any(q['cls'] in good for q in g) or not g or g[0].get('jd') is None: continue
            hit=None
            for h in gs:
                if h is g or not any(q['cls'] in good for q in h): continue
                for q in g:
                    for u in h:
                        if q.get('month_id') and u.get('month_id') and u['cls'] in good and q['path']!=u['path'] and near(q['gz'],u['gz']) and (q['year'],q['month'],q['leap'])==(u['year'],u['month'],u['leap']) and abs((q['jd'] or 0)-(u['jd'] or 0))<=62 and (q['kind2']!='PS' or same_t(q['target'],u['target'])): hit=h
            if hit is not None:
                for q in g: q['variant']=1
                hit.extend(g); gs.remove(g)
    ev=[]
    for k,gs in G.items():
        for g in gs:
            best=min(g,key=lambda q:(RK[q['cls']],0 if q.get('prec')=='d' else 1,0 if q['cid'][0]=='C' else 1,-len(q['quote'])))
            e=dict(best); e['members']=[q['id'] for q in g]; e['nsrc']=len({q['path'] for q in g}); e['books']=sorted({q['book'] for q in g}); ev.append(e)
    return ev
if __name__=='__main__':
    J=json.load(open('work/judged.json')); ev=build(J); json.dump(ev,open('work/events_sky.json','w'),ensure_ascii=False); json.dump(J,open('work/judged.json','w'),ensure_ascii=False)
    c=collections.Counter((e['kind2'],e['cls']) for e in ev)
    print(len(J),'条 →',len(ev),'事件')
    for t in('SE','PS','PP','MP','MULTI'): n=sum(v for k,v in c.items() if k[0]==t); print(t,n,{k[1]:v for k,v in c.items() if k[0]==t})
