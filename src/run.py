"""records_raw.csv → 判定 → work/judged.json"""
import csv,json,sys,re,collections,numpy as np
sys.path.insert(0,'src')
import engine as E, dates as D, stars as S, sites
SEAS={'春':(1,2,3),'夏':(4,5,6),'秋':(7,8,9),'冬':(10,11,12)}
NB={'日':'日','月':'月','水':'水星','金':'金星','火':'火星','木':'木星','土':'土星','太白':'金星','荧惑':'火星','岁星':'木星','填星':'土星','镇星':'土星','辰星':'水星','太阴':'月','岁':'木星','填':'土星','镇':'土星','辰':'水星'}
def body(x):
    x=(x or '').strip(); 
    if x in NB.values(): return x
    if x in NB: return NB[x]
    for k,v in NB.items():
        if len(k)>1 and k in x: return v
    return None
def multi(x,y=''):
    z=re.split(r'[+、,，/]',(x or '')+'+'+(y or '')); o=[]
    for q in z:
        b=body(q)
        if b and b not in o: o.append(b)
    if '五星' in (x or '') or '五纬' in (x or ''): o=['水星','金星','火星','木星','土星']
    if '四星' in (x or '') and len(o)<4: pass
    return o
LUN={'隐':-721,'桓':-710,'庄':-692,'闵':-660,'僖':-658,'文':-625,'宣':-607,'成':-589,'襄':-571,'昭':-540,'定':-508,'哀':-493}
def num(x):
    try:return int(x)
    except: return None
UNSEEN=re.compile('阴云不见|云阴不见|阴雨不见|阴雪不见|不见不食|当食不|不食|不亏|当蚀不|阴晦不见|云不见|云翳不见|雨不见|不应|雪不见|不亏食|当亏不亏|不验|太史言当|奏日应|预报|以阴云|阴不见|有云不见|不见,应|晦不见')
def parse(r):
    """→ dict(ok, why, rec, cands=[(d,monthrec|None,gz|None,a,b,prec)])"""
    ty=r['type']; o=dict(type=ty,verb=r['verb'],b1=body(r['body1']),b2=None)
    note=r['note']; why=None
    if ty=='SE': o['b1']='日'
    elif ty=='PS':
        if o['b1'] is None or o['b1'] in('月','日'): 
            why='天体不明'
        o['tg']=S.resolve(r['target']); 
        if o['tg'] is None or not(o['tg']['stars'] or o['tg']['poly']): why='目标星官不明'
    elif ty in('PP','MP'):
        o['b2']=body(r['target'])
        if ty=='MP':
            if o['b1']!='月' and o['b2']=='月': o['b1'],o['b2']='月',o['b1']
            if o['b1']!='月' or o['b2'] in(None,'月','日'): why='天体不明'
        elif o['b1'] in(None,'月','日') or o['b2'] in(None,'月','日') or o['b1']==o['b2']: why='天体不明'
    elif ty=='MULTI':
        bs=[b for b in multi(r['body1'],r['target']) if b not in('月','日')]; o['bs']=bs
        if len(bs)<2: why='天体不明'
        elif re.search('见|伏',r['verb'] or '') and not re.search('聚|合|会',r['verb'] or ''): why='只说同时可见或隐没，不检验聚合'
        elif len(bs)==2: o.update(type='PP',b1=bs[0],b2=bs[1])
        if o['type'] in('PP','MP') and re.fullmatch('.{0,2}见.{0,3}',r['verb'] or ''): why='只说同时可见或隐没，不检验聚合'
    if ty in('PP','MP') and re.search('见',r['verb'] or '') and not why: why='只说同时可见或隐没，不检验聚合'
    if ty=='PS': o['elided']=not re.search('荧惑|太白|[岁填镇辰]星|[火金木土水镇填]|两星|二星',r['quote'])
    if o['type']=='PP' and (r['place'] or '')[:1] in S.XIU: o['inx']=r['place'][0]
    vb=re.sub('[（(].*','',r['verb'] or '')
    if ty=='PS' and vb and re.search('遂'+re.escape(vb[:1]),r['quote']): o['follow']=1
    if why: return dict(ok=False,why=why,rec=o,cands=[])
    y=num(r['year']); m=num(r['month']); gz=r['gz'] if r['gz'] in D.GI else None; lp=1 if r['leap']=='1' else 0
    dn=r['daynote']; cands=[]
    if y is None: return dict(ok=False,why='无年份',rec=o,cands=[])
    # 春秋
    k=(r['ruler'] or '')[:1]
    if (r['era'] in('-','') or '公' in r['era']) and '公' in (r['ruler']+r['era']):
        k=(r['ruler'] if '公' in r['ruler'] else r['era']).replace('鲁','')[0]
        if k in E.LUN:
            o['cq']=(k,y,m); z=E.cqdays(k,y,m,gz)
            if gz: cands=[('春秋',None,gz,j,j,'d') for j in z]
            else: cands=[('春秋',None,None,z[0],z[1],'m')]
            return dict(ok=True,why=None,rec=o,cands=cands)
    if m is not None:
        ms=D.months2(r['book'],r['ruler'],r['era'],y,m,lp)
        for d,x in ms:
            if gz:
                j=D.days_in(x,gz)
                cands.append((d,x,gz,j,j,'d') if j else (d,x,gz,None,None,'bad'))
            elif dn.startswith('d') and num(dn[1:]): 
                j=x['jd_first']+num(dn[1:])-1; cands.append((d,x,D.GZ60[D.gz_of(j)],j,j,'d'))
            elif dn=='朔': cands.append((d,x,None,x['jd_first'],x['jd_first'],'m1'))
            elif dn=='晦': cands.append((d,x,None,x['jd_last'],x['jd_last'],'m1'))
            else: cands.append((d,x,None,x['jd_first'],x['jd_last'],'m'))
        if not ms: return dict(ok=False,why='年号或月份不存在',rec=o,cands=[])
    else:
        ms=D.months(r['book'],r['ruler'],r['era'],y,None)
        if lp and ms: ms=[x for x in D.civil(ms) if x[1]['leap']]
        if not ms: return dict(ok=False,why='年号年份不存在',rec=o,cands=[])
        by=collections.OrderedDict()
        for d,x in ms: by.setdefault(d,[]).append(x)
        for d,xs in by.items():
            # 同名年号分开
            xs.sort(key=lambda x:x['jd_first']); gr=[[xs[0]]]
            for x in xs[1:]:
                if x['jd_first']-gr[-1][-1]['jd_first']>70: gr.append([x])
                else: gr[-1].append(x)
            for g in gr:
                if r['month'] in SEAS:
                    g=[x for x in g if x['month'] in SEAS[r['month']]]
                    if g: cands.append((d,g[0],None,g[0]['jd_first']-7,g[-1]['jd_last']+7,'s'))
                elif gz: 
                    for x in g:
                        j=D.days_in(x,gz,0)
                        if j: cands.append((d,x,gz,j,j,'d?'))
                else: cands.append((d,g[0],None,g[0]['jd_first'],g[-1]['jd_last'],'y'))
        if gz and not cands: return dict(ok=False,why='无月份且干支不合',rec=o,cands=[])
    return dict(ok=True,why=None,rec=o,cands=cands)
def pick(rows):
    """同名年号消歧：先政权提示/史书顺序，再看干支是否可行，再看同卷相邻记录"""
    prev={}
    for r in rows:
        p=r['p']; c=p['cands']
        if len(c)>1 and not any(x[0]=='春秋' for x in c):
            good=[x for x in c if x[5]!='bad'] or c
            if len(good)>1 and good[0][5]!='d?':
                key=(r['cid'],r['path']); q=prev.get(key)
                if q: good=sorted(good,key=lambda x:abs((x[1]['jd_first'])-q))
            p['cands']=good if good[0][5]=='d?' else good[:1]
        c=p['cands']
        if len(c)==1 and c[0][1]: prev[(r['cid'],r['path'])]=c[0][1]['jd_first']
BLK=list(csv.DictReader(open('data/blocks.csv',encoding='utf-8')))
def block(r,best):
    """成段错位：data/blocks.csv 里登记的段落，按整段位移重算"""
    if best is None or best['cls'] not in('没发生','改一字就吻合','无法判断'): return best
    for b in BLK:
        if r['path']!=b['path'] or not int(b['l1'])<=int(r['line'])<=int(b['l2']) or not r['p']['cands']: continue
        d,x,gz,a,e,prec=r['p']['cands'][0]
        if x is None: continue
        rec=dict(r['p']['rec']); sh=int(b['years'])
        for _,m in D.civil([(d,x)],sh):
            if m['month']!=x['month'] or m['leap']!=x['leap']: continue
            if gz: j=D.days_in(m,gz); w=(j,j,'d') if j else None
            elif prec=='m': w=(m['jd_first'],m['jd_last'],'m')
            elif prec=='s': w=(a+m['jd_first']-x['jd_first'],e+m['jd_first']-x['jd_first'],'s')
            else: w=None
            if not w: continue
            cap=sites.CAP(d,w[0]); g=E.geom(dict(rec,cap=cap),w[0],w[1],E.SITE[cap],prec=w[2])
            if g['state'] in('ok','invis'): return dict(best,cls='改一字就吻合',why='成段错位',fix=['整段',b['desc']],fixjd=g.get('day') or g.get('t') or w[0],nfix=1,fixd=g.get('d'))
    return best
OVR=[(x['path'],x['quote'],x['why']) for x in csv.DictReader(open('data/overrides.csv',encoding='utf-8'))]
def judge_row(r):
    for a,b,w in OVR:
        if r['path']==a and b in r['quote']: return dict(cls='无法判断',why='剔除：'+w)
    p=r['p']; rec=p['rec']
    if not p['ok']: return dict(cls='无法判断',why=p['why'])
    best=None
    for d,x,gz,a,b,prec in p['cands']:
        if prec=='bad':       # 干支不在该月
            cap=sites.CAP(d,x['jd_first']); L=E.alts(d,x,gz); fx=[]
            for kind,desc,s,e in L:
                c2=sites.CAP(d,s); h=E.geom(dict(rec,cap=c2),s,e,E.SITE[c2],strict=True)
                if h['state']=='ok': fx.append((kind,desc,s,h.get('d'),h.get('magcap')))
            o={'干支':0,'日月':1,'星名':1,'脱字':1,'月份':2,'年份':3}; fx.sort(key=lambda f:(o[f[0]],f[3] or 0))
            mg=E.geom(dict(rec,cap=cap),x['jd_first'],x['jd_last'],E.SITE[cap],prec='m')
            if fx: res=dict(cls='改一字就吻合',why='干支不在该月',fix=fx[0][:2],fixjd=fx[0][2],nfix=len(fx),d=None,jd=x['jd_first'],prec='bad',monthd=mg['d'])
            elif mg['state']=='no' : res=dict(cls='没发生',why='干支不在该月，且整月无此天象',d=mg['d'],jd=x['jd_first'],prec='bad')
            else: res=dict(cls='无法判断',why='干支不在该月',d=mg['d'],jd=x['jd_first'],prec='bad')
            res.update(dyn=d,month_id=x['month_id'])
        else:
            pr={'d':'d','d?':'d','m1':'d','m':'m','s':'s','y':'y'}[prec]
            g,fx=E.judge(rec,d,x if prec in('d','m','m1') else None,gz,a,b,pr)
            res=dict(d=g.get('d'),t=g.get('t'),tv=g.get('tv'),jd=a,jd2=b,prec=prec[0] if prec!='m1' else 'm1',dyn=d,mag=g.get('mag'),magcap=g.get('magcap'),m2=g.get('m2'),mc2=g.get('mc2'),ecl=g.get('i'),month_id=x['month_id'] if x else None)
            if g['state']=='ok': res['cls']='吻合'
            elif g['state']=='invis': res['cls']='当时看不见'
            elif g['state']=='lon': res['cls']='无法判断';res['why']='黄经相合但纬度偏离，星官认定存疑'
            elif g['state']=='gray': res['cls']='无法判断';res['why']='角距在中间带'
            elif fx: res.update(cls='改一字就吻合',fix=fx[0][:2],fixjd=fx[0][2],nfix=len(fx),fixes=[f[:2] for f in fx[:6]])
            else: res['cls']='没发生'
        rk={'吻合':0,'当时看不见':1,'无法判断':2,'改一字就吻合':3,'没发生':4}
        if best is None or rk[res['cls']]<rk[best['cls']]: best=res
    best=block(r,best)
    if rec['type']=='SE' and UNSEEN.search(r['note']+r['quote']) and best is not None:
        best=dict(best,cls0=best['cls'],cls='无法判断',why='原文自称未见或当食不食')
    return best
def load(f='work/records_raw.csv'):
    R=list(csv.DictReader(open(f,encoding='utf-8')))
    fixcsv={}
    for x in csv.DictReader(open('data/corrections.csv',encoding='utf-8')): fixcsv.setdefault((x['path'],x['quote']),[]).append(x)
    for r in R:
        for x in fixcsv.get((r['path'],r['quote']),[]): r[x['field']]=x['value']; r['note']=(r['note'] if r['note']!='-' else '')+'｜校正提取：'+x['why']
        r['p']=parse(r)
    pick(R); return R
if __name__=='__main__':
    R=load(sys.argv[1] if len(sys.argv)>1 else 'work/records_raw.csv'); out=[]
    for i,r in enumerate(R):
        j=judge_row(r); q={k:v for k,v in r.items() if k!='p'}; rec=r['p']['rec']
        q.update(j); q['b1n']=rec.get('b1');q['b2n']=rec.get('b2');q['bs']=rec.get('bs');q['kind2']=rec['type']; out.append(q)
    json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else 'work/judged.json','w'),ensure_ascii=False,default=float)
    c=collections.Counter((q['type'],q['cls']) for q in out); 
    for t in('SE','PS','PP','MP','MULTI'): print(t,{k[1]:v for k,v in c.items() if k[0]==t})
    print(collections.Counter(q.get('why') for q in out if q['cls']=='无法判断'))
