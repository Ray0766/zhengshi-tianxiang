"""判定引擎：按 CRITERIA.md 执行"""
import numpy as np,json,re,sys,math,collections
sys.path.insert(0,'src')
import dates as D, stars as S, sites
J0=1452000
P=np.load('data/planets_daily.npy',mmap_mode='r'); P=np.asarray(P)
try: MOON=np.asarray(np.load('data/moon_3h.npy',mmap_mode='r'))
except Exception: MOON=None
_pz=np.load('data/precession.npz'); PY=_pz['years'];PM=_pz['P']
EC=json.load(open('data/eclipses.json')); GR=EC['grid']; ECL=EC['ecl']
ET=np.array([e[0] for e in ECL]); 
BI={'日':0,'水星':1,'金星':2,'火星':3,'木星':4,'土星':5}
def yr(j): return 2000+(j-2451545)/365.25
_v={}
def starvec(hips,j):
    y=int(round(yr(j)/25)*25); k=(tuple(hips),y)
    if k not in _v: _v[k]=np.array([S.vec(h,y) for h in hips if h in S.HYG])
    return _v[k]
def rotP(j): return PM[min(max(int(round(yr(j)))-PY[0],0),len(PY)-1)]
def radec(v,j):
    w=v@rotP(j).T; return np.degrees(np.arctan2(w[...,1],w[...,0]))%360,np.degrees(np.arcsin(np.clip(w[...,2]/np.linalg.norm(w,axis=-1),-1,1)))
def seg(a,b):
    """a..b（JDN）每 12 小时的行星方向，返回 (时刻, 数组[n,6,3])"""
    a=max(a,J0+3);b=min(b,J0+len(P)-3); X=P[a-J0:b-J0+1]
    m=(X[:-1]+X[1:]);m/=np.linalg.norm(m,axis=2,keepdims=True)
    n=len(X); O=np.empty((2*n-1,6,3),np.float32);O[0::2]=X;O[1::2]=m
    return a+np.arange(2*n-1)/2.0,O
def ang(c): return np.degrees(np.arccos(np.clip(c,-1,1)))
def gmst(t):
    T=(t-2451545.0)/36525; return (280.46061837+360.98564736629*(t-2451545.0)+0.000387933*T*T-T**3/38710000)%360
SUNLIM={2:-5,4:-7,1:-9,3:-9,5:-9}
def nightvis(t0,bodies,site,moon=False,step=1/48.):
    """t0（JD，约当地 20 时）前后 ±0.75 天内行星可见的时刻掩码；返回 (t, mask, alt)"""
    lat,lon=site; t=t0+np.arange(-0.75,0.75,step); i=int(round(t0-J0)); ph=math.radians(lat)
    X=P[i]; ra,de=radec(X,t0); th=np.radians(gmst(t)+lon)
    alt=lambda k: np.degrees(np.arcsin(np.sin(ph)*np.sin(np.radians(de[k]))+np.cos(ph)*np.cos(np.radians(de[k]))*np.cos(th-np.radians(ra[k]))))
    s=alt(0); m=np.ones(len(t),bool)
    for b in bodies: m&=(alt(b)>=3)&(s<=SUNLIM[b])
    return t,m,s
SITE={g[0]:(g[1],g[2]) for g in sites.GRID}
def XIUR(x,j):
    k=S.XIU.index(x); a,_=radec(starvec([S.DET[x]],j)[0],j); b,_=radec(starvec([S.DET[S.XIU[(k+1)%28]]],j)[0],j); return float(a),float(b)
def in_ra(ra,a,b):
    w=(b-a)%360
    if w>180: w=0
    d=(ra-a)%360
    out=np.where(d<=w,0,np.minimum(d-w,360-d)); return out
def polyvec(name,j):
    if name=='太微': h=S.WALL
    elif name=='天市': h=S.TIANSHI
    return starvec(h,j)
def polydist(V,name,j):
    if name in('端门','左掖门','右掖门'):
        a,b={'端门':(60129,57757),'左掖门':(60129,61941),'右掖门':(57757,55434)}[name]
        q=starvec([a],j)[0]+starvec([b],j)[0]; q/=np.linalg.norm(q); return ang(V@q)
    Q=polyvec(name,j); c=Q.mean(0);c/=np.linalg.norm(c)
    e=np.cross([0,0,1],c);e/=np.linalg.norm(e);n=np.cross(c,e)
    def proj(v): z=v@c; return np.stack([v@e/z,v@n/z],-1),z
    q,_=proj(Q); p,z=proj(V); p=np.atleast_2d(p); best=np.full(len(p),1e9); inside=np.zeros(len(p),bool)
    for i in range(len(q)):
        a=q[i];b=q[(i+1)%len(q)]; ab=b-a; tt=np.clip(((p-a)@ab)/(ab@ab),0,1); d=np.linalg.norm(p-(a+tt[:,None]*ab),axis=1); best=np.minimum(best,d)
        c1=(a[1]>p[:,1])!=(b[1]>p[:,1]); xs=a[0]+(p[:,1]-a[1])/((b[1]-a[1]) or 1e-12)*ab[0]; inside^=c1&(p[:,0]<xs)
    d=np.degrees(np.arctan(best)); d=np.where(inside,0,d); return np.where(np.atleast_1d(z)>0.3,d,90)
NEAR=re.compile('[犯掩奄凌陵触食蚀袭干乘烁贯绕加磨薄斗]')
HE=re.compile('合|同|会|聚|俱|并|在|从|宿|集|随')
# ---------- 目标距离 ----------
def dist_ps(V,j,tg,verb):
    """V[n,3] 行星方向；返回距离数组与阈值组"""
    ds=[]; region=not NEAR.search(verb)
    if tg['stars']: ds.append(ang(V@starvec(tg['stars'],j).T).min(1))
    if tg['poly'] and (region or tg['poly'] in('端门','左掖门','右掖门') or tg['kind']=='region'): ds.append(polydist(V,tg['poly'],j))
    if tg['xiu'] and region:
        ra,de=radec(V,j)
        for x in tg['xiu']:
            a,b=XIUR(x,j); ds.append(in_ra(ra,a,b)*np.cos(np.radians(de)))
    return np.min(ds,axis=0),region or tg['kind']=='region'
def TH(typ,region,he,strict):
    if typ=='PS': g=(3,8) if region else (2.5,6); s=1.0 if region else 1.5
    elif typ in('PP','MP'): g=(5,12) if he else (2.5,6); s=3.0 if he else 1.5
    else: g=(25,45); s=20
    return (s,1e9) if strict else g
def moonvec(t):
    x=(np.asarray(t)-J0)*8; i=np.floor(x).astype(int); f=(x-i)[...,None]
    i=np.clip(i,1,len(MOON)-3); a,b,c,d=MOON[i-1],MOON[i],MOON[i+1],MOON[i+2]
    return -f*(f-1)*(f-2)/6*a+(f+1)*(f-1)*(f-2)/2*b-(f+1)*f*(f-2)/2*c+(f+1)*f*(f-1)/6*d
def moon_topo(t,site,j):
    lat,lon=site; ph=math.radians(lat); e2=0.00669438; C=1/math.sqrt(1-e2*math.sin(ph)**2); th=np.radians(gmst(t)+lon)
    o=np.stack([C*math.cos(ph)*np.cos(th),C*math.cos(ph)*np.sin(th),np.full(len(t),C*(1-e2)*math.sin(ph))],-1)
    z=np.stack([math.cos(ph)*np.cos(th),math.cos(ph)*np.sin(th),np.full(len(t),math.sin(ph))],-1)
    R=rotP(j); m=moonvec(t)-o@R; zz=z@R; m/=np.linalg.norm(m,axis=1)[:,None]; return m,zz
def pl_at(t,b):
    x=np.asarray(t)-J0; i=np.floor(x).astype(int); f=(x-i)[:,None]; v=P[i,b]*(1-f)+P[i+1,b]*f; return v/np.linalg.norm(v,axis=1)[:,None]
# ---------- 单窗口几何 ----------
def moonstar(rec,a,b,site):
    t=np.arange(a-1.05,b+1.55,1/48.); jm=(a+b)/2; m,z=moon_topo(t,site,jm); sun=pl_at(t,0); alt=lambda v: np.degrees(np.arcsin(np.clip((v*z).sum(1),-1,1)))
    V=starvec(rec['tg']['stars'],jm); sep=ang(m@V.T).min(1); vis=(alt(sun)<=-8)&(alt(m)>=0)
    if not vis.any(): return dict(state='no',d=float(sep.min()),t=float(t[sep.argmin()]))
    sv=np.where(vis,sep,999); k=int(sv.argmin()); return dict(state='ok' if sv[k]<=1.5 else 'no',d=float(sv[k]),t=float(t[k]))
def lunecl(a,site):
    """变更 3g：该日夜间都城可见月食（本影食分 ≥0.05）"""
    import swisseph as swe
    r=swe.lun_eclipse_when(a-1.5,swe.FLG_MOSEPH); t=r[1][0]
    if t>a+1.1 or t<a-1.1: return None
    g=(site[1],site[0],0.0)
    for x in (t,r[1][2] or t,r[1][3] or t):
        _,q=swe.lun_eclipse_how(x,g,swe.FLG_MOSEPH)
        if q[0]>=0.05 and q[5]>0: return dict(t=float(x),mag=float(q[0]))
    return None
def geom(rec,a,b,site,strict=False,prec='d'):
    if rec.get('moon'): return moonstar(rec,a,b,site)
    if rec.get('follow') and prec=='d': b=b+30
    """返回 dict(state=ok/invis/gray/no, d=最小距离, t=时刻)"""
    ty=rec['type']; verb=rec['verb'] or ''
    if ty=='SE':
        lo,hi=a-1-0.85,b+1+0.20   # 当地日界（东经约 110°，-7.3h），容差 ±1 日
        i=np.searchsorted(ET,lo); best=None
        while i<len(ET) and ET[i]<=hi:
            e=ECL[i]; m=max(e[3][0]); mc=e[3][0][GR.index(rec['cap'])] if rec.get('cap') in GR else m
            c=dict(i=int(i),t=float(e[0]),mag=m,magcap=mc,m2=[max(e[3][1]),max(e[3][2])],mc2=[e[3][1][GR.index(rec['cap'])],e[3][2][GR.index(rec['cap'])]] if rec.get('cap') in GR else [0,0])
            if best is None or (c['magcap'],c['mag'])>(best['magcap'],best['mag']): best=c
            i+=1
        if best is None: return dict(state='no',d=None,t=None)
        if strict: return dict(best,state='ok' if best['magcap']>=0.10 else 'no',d=0)
        best['d']=0; best['state']='ok' if best['mag']>=0.02 else 'invis'; return best
    he=bool(HE.search(verb)) and not NEAR.search(verb)
    if ty=='MP':
        pb=BI[rec['b2']]; t=np.arange(a-1+0.0,b+1.01,1/48. if b-a<10 else 1/24.)   # D-1 晚 至 D+1 晨：JD 整数=当地约 20 时
        t=np.arange(a-1.05,b+1.55,1/48. if b-a<10 else 1/24.)   # 变更 3d：D-1 晚到 D+2 晨
        jm=(a+b)/2; m,z=moon_topo(t,site,jm); q=pl_at(t,pb); sun=pl_at(t,0)
        sep=ang((m*q).sum(1)); alt=lambda v: np.degrees(np.arcsin(np.clip((v*z).sum(1),-1,1)))
        vis=(alt(sun)<=SUNLIM[pb]+1)&(alt(m)>=0)&(alt(q)>=2)
        ok,no=TH('MP',False,he,strict); k=int(sep.argmin()); r=dict(d=float(sep[k]),t=float(t[k]))
        if vis.any():
            sv=np.where(vis,sep,999); kv=int(sv.argmin()); r.update(dv=float(sv[kv]),tv=float(t[kv]))
            if sv[kv]<=ok: return dict(r,state='ok',d=r['dv'],t=r['tv'])
        if sep[k]<=ok: return dict(r,state='invis')
        return dict(r,state='gray' if sep[k]<no else 'no')
    pad=2 if prec=='d' else 3
    T,X=seg(a-pad,b+pad); jm=(a+b)//2
    if ty=='PS':
        bi=BI[rec['b1']]; d,reg=dist_ps(X[:,bi],jm,rec['tg'],verb); bodies=[bi]; ok,no=TH('PS',reg,he,strict)
    elif ty=='PP':
        b1,b2=BI[rec['b1']],BI[rec['b2']]; d=ang((X[:,b1]*X[:,b2]).sum(1)); bodies=[b1,b2]; ok,no=TH('PP',False,he,strict)
        if he and not strict:
            r1,_=radec(X[:,b1],jm);r2,_=radec(X[:,b2],jm); det=np.array([XIUR(x,jm)[0] for x in S.XIU]); o=np.argsort(det)
            same=np.searchsorted(det[o],r1)%28==np.searchsorted(det[o],r2)%28; d=np.where(same&(d<=15),np.minimum(d,5),d)
            if rec.get('inx'):    # 变更 3f：原文写明同在某宿
                A,B=XIUR(rec['inx'],jm); d=np.where((in_ra(r1,A,B)<=1)&(in_ra(r2,A,B)<=1),np.minimum(d,5),d)
    else:
        bs=[BI[x] for x in rec['bs']]; bodies=bs
        R=rotP(jm); eps=math.radians(23.44); w=X[:,bs]; lon=np.degrees(np.arctan2(w[...,1]*math.cos(eps)+w[...,2]*math.sin(eps),w[...,0]))%360
        ls=np.sort(lon,axis=1); gaps=np.diff(np.concatenate([ls,ls[:,:1]+360],1),axis=1); d=360-gaps.max(1); ok,no=(20,1e9) if strict else ((30,50) if len(bs)>=5 else (25,45))
    k=int(d.argmin()); r=dict(d=float(d[k]),t=float(T[k]))
    if ty=='PS' and d[k]>ok and not strict and prec=='d' and rec['tg']['stars'] and rec['tg']['poly'] is None:
        # 变更 1：黄经相合而纬度偏离 → 不当作不成立
        ce,se=math.cos(math.radians(23.44)),math.sin(math.radians(23.44)); L=lambda v: np.degrees(np.arctan2(v[...,1]*ce+v[...,2]*se,v[...,0]))
        a1=L(X[:,bodies[0]].astype(float)); a2=L(starvec(rec['tg']['stars'],jm)); dl=np.abs((a1[:,None]-a2[None]+540)%360-180)
        if dl.min()<=2.5: return dict(r,state='lon',dl=float(dl.min()))
        if rec['tg']['xiu']:      # 变更 3e：“犯某宿”而行星确在该宿赤经范围内
            rr,_=radec(X[:,bodies[0]].astype(float),jm)
            if min(in_ra(rr,*XIUR(x,jm)).min() for x in rec['tg']['xiu'])==0: return dict(r,state='lon',dl=0.0)
    if d[k]<=ok:
        idx=np.where(d<=ok)[0]; idx=idx[np.argsort(np.abs(T[idx]-(a+b)/2))] if prec=='d' else idx[np.argsort(d[idx])]
        days=[]; 
        for x in idx:
            q=int(round(T[x]))
            if q not in days: days.append(q)
        for q in (days if len(days)<=12 else days[::max(1,len(days)//12)]):
            t,m,s=nightvis(q,bodies,site)
            if m.any(): 
                kk=np.where(np.abs(T-q)<0.6)[0]; return dict(r,state='ok',tv=float(t[m][len(t[m])//2]),day=q)
        return dict(r,state='invis')
    return dict(r,state='gray' if d[k]<no else 'no')
# ---------- 一字之差 ----------
CN='零一二三四五六七八九'
def cn(n):
    if n<=10: return '十' if n==10 else CN[n]
    t,o=divmod(n,10); return ('' if t==1 else CN[t])+'十'+(CN[o] if o else '')
def yn(y): return '元' if y==1 else cn(y)
def mn(m): return '正' if m==1 else cn(m)
def ed1(a,b):
    if a==b: return False
    if len(a)==len(b): return sum(x!=y for x,y in zip(a,b))==1
    if abs(len(a)-len(b))!=1: return False
    if len(a)>len(b): a,b=b,a
    return any(b[:i]+b[i+1:]==a for i in range(len(b)))
YALT={n:[m for m in range(1,62) if ed1(cn(n),cn(m))] for n in range(1,62)}
MALT={n:[m for m in range(1,13) if ed1(cn(n),cn(m))] for n in range(1,13)}
_eraidx=None
def eraidx():
    global _eraidx
    if _eraidx is None:
        _eraidx=collections.defaultdict(list)
        for d,v in D.DY.items():
            for r in v: _eraidx[(d,r['era'],r['year'],r['month'],r['leap'])].append(r)
    return _eraidx
def same_era(d,r,y,m,l):
    E=eraidx().get((d,r['era'],y,m,l),[])
    if not E and y>r['year'] and y-r['year']<=2: return [x for _,x in D.civil([(d,r)],y-r['year']) if x['month']==m and x['leap']==l]
    if r['era'].startswith('（'): E=[x for x in E if x['emperor'][:2]==r['emperor'][:2]]
    return E
def alts(d,r,gz):
    """产生 (种类, 说明, a, b)"""
    out=[]
    if gz:
        s,b=gz
        for g in D.GZ60:
            if (g[0]==s)!=(g[1]==b):
                j=D.days_in(r,g)
                if j: out.append(('干支',f'{gz}→{g}',j,j))
    def add(kind,desc,x):
        if gz:
            j=D.days_in(x,gz)
            if j: out.append((kind,desc,j,j))
        else: out.append((kind,desc,x['jd_first'],x['jd_last']))
    y,m,l=r['year'],r['month'],r['leap']
    if m>0:
        seen=set()
        for m2 in MALT[m]:
            for x in same_era(d,r,y,m2,l):
                if x['jd_first'] not in seen: seen.add(x['jd_first']);add('月份',f'{mn(m)}月→{mn(m2)}月',x)
        for x in same_era(d,r,y,m,1-l):
            if x['jd_first'] not in seen: seen.add(x['jd_first']);add('月份','加“闰”' if not l else '去“闰”',x)
    for y2 in YALT.get(y,[]):
        for x in same_era(d,r,y2,m,l)[:1]: add('年份',f'{yn(y)}年→{yn(y2)}年',x)
    return out
SW={'木星':['土星','水星'],'土星':['木星','水星'],'水星':['木星','土星']}
CC={'木星':'岁','土星':'填','水星':'辰'}
LR={60129:57757,57757:60129}
def swaps(rec):
    out=[]
    if rec['type']=='PS' and rec['tg']['stars'] in([60129],[57757]):
        out.append(('星名','左右执法互换',dict(rec,tg=dict(rec['tg'],stars=[LR[rec['tg']['stars'][0]]]))))
    if rec['type']=='PS' and rec.get('elided') and rec['tg']['stars'] and rec['tg']['poly'] is None: out.append(('脱字','补主语“月”',dict(rec,moon=1)))
    for k in('b1','b2'):
        v=rec.get(k)
        if rec['type'] in('PS','PP','MP') and v in SW and not(rec['type']=='PS' and k=='b2'):
            for w in SW[v]:
                if w in(rec.get('b1'),rec.get('b2')): continue
                q=dict(rec);q[k]=w; out.append(('星名',f'{CC[v]}→{CC[w]}',q))
    return out
LUN={'隐':-721,'桓':-710,'庄':-692,'闵':-660,'僖':-658,'文':-625,'宣':-607,'成':-589,'襄':-571,'昭':-540,'定':-508,'哀':-493}
def cqdays(k,y,m,gz):
    import swisseph as swe
    base=int(swe.julday(LUN[k]+y-1,1,1,12,0)); c0=base+(m-1)*29.53-10 if m else base
    if gz is None: return [int(c0-32),int(c0+62)]
    j=int(c0-32); j+=(D.GI[gz]-D.gz_of(j))%60; o=[]
    while j<=c0+62: o.append(j); j+=60
    return o
def judge(rec,d,r,gz,a,b,prec):
    """rec: 已解析；(d,r)=政权与月记录(可空)；gz 干支或 None；a..b 窗口；prec d/m/s/y"""
    rec=dict(rec,cap=sites.CAP(d,a)); site=SITE[rec['cap']]
    g=geom(rec,a,b,site,prec=prec)
    if g['state'] in('ok','invis','gray','lon'): return g,[]
    fixes=[]
    if rec.get('cq') and prec=='d' and gz:
        k0,y0,m0=rec['cq']; W=[]
        for g2 in D.GZ60:
            if (g2[0]==gz[0])!=(g2[1]==gz[1]): W.append(('干支',f'{gz}→{g2}',y0,m0,g2))
        if m0:
            for m2 in MALT[m0]: W.append(('月份',f'{mn(m0)}月→{mn(m2)}月',y0,m2,gz))
        for y2 in YALT.get(y0,[]): W.append(('年份',f'{yn(y0)}年→{yn(y2)}年',y2,m0,gz))
        for kind,desc,y,m,g2 in W:
            for x in cqdays(k0,y,m,g2):
                h=geom(dict(rec,cap='曲阜'),x,x,SITE['曲阜'],strict=True)
                if h['state']=='ok': fixes.append((kind,desc,x,h.get('d'),h.get('magcap')));break
    if prec in('d','m') and r is not None:
        L=alts(d,r,gz if prec=='d' else None)
        for kind,desc,x,y in L:
            h=geom(dict(rec,cap=sites.CAP(d,x)),x,y,SITE[sites.CAP(d,x)],strict=True,prec=prec)
            if h['state']=='ok': fixes.append((kind,desc,x,h.get('d'),h.get('magcap')))
    if rec['type']=='SE' and prec=='d':
        h=lunecl(a,site)
        if h: fixes.append(('日月','日食→月食',a,0,None))
    for kind,desc,q in swaps(rec) if prec in('d','m') else []:
        if q.get('moon') and prec!='d': continue
        h=geom(q,a,b,site,strict=True,prec=prec)
        if h['state']=='ok': fixes.append((kind,desc,a,h['d'],None))
    o={'干支':0,'日月':1,'星名':1,'脱字':1,'月份':2,'年份':3}; fixes.sort(key=lambda f:(o[f[0]],f[3] or 0))
    return g,fixes
