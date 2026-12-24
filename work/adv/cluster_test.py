"""唱反调：整簇重算主检验 + 精确区间 + 功效。只读 work/events_sky.json、political.csv"""
import json,csv,sys,collections,numpy as np
from math import erf
sys.path.insert(0,'src'); sys.argv=['x']
import stats as S, dates as D
rng=np.random.default_rng(1)
SE,PL=S.SE,S.PL
def prep(ev,kinds,lo,hi,pos=('没发生',),neg=('吻合',),strat=S.stratum):
    X=[e for e in ev if e['cls'] in pos+neg]; y=np.array([e['cls'] in pos for e in X],int); h=np.array([S.hit(e,kinds,lo,hi) for e in X])
    g=collections.defaultdict(list)
    for i,e in enumerate(X): g[strat(e)].append(i)
    return X,y,h,[np.array(v) for v in g.values() if 0<y[v].sum()<len(v)]
def hyper(y,h,use,n=20000):
    obs=sum((y[v]*h[v]).sum() for v in use); ex=sum(y[v].sum()*h[v].mean() for v in use); c=np.zeros(n)
    for v in use: H=h[v].sum(); c+=rng.hypergeometric(H,len(v)-H,y[v].sum(),size=n)
    return obs,ex,(1+(c>=obs).sum())/(n+1),c.std()
def ck(e): return (e['path'],e['line'])
def block(X,y,h,use,n=20000,key=ck):
    """层内：把同一原文行的标签串整块洗牌后贴回按行序排列的位置"""
    tot=np.zeros(n); obs=0; nb=0
    for v in use:
        v=np.array(sorted(v,key=lambda i:(X[i]['path'],int(X[i]['line']),X[i]['jd']))); 
        b=collections.OrderedDict()
        for i in v: b.setdefault(key(X[i]),[]).append(y[i])
        B=[np.array(q) for q in b.values()]; nb+=len(B); hv=h[v]; obs+=(hv*y[v]).sum()
        for k in range(n):
            o=rng.permutation(len(B)); tot[k]+=(np.concatenate([B[j] for j in o])*hv).sum()
    return obs,tot.mean(),(1+(tot>=obs-1e-9).sum())/(n+1),tot.std(),nb
def robust(X,y,h,use,key=ck,n=20000):
    """簇稳健：分层得分按原文行相加；正态 p 与随机翻号 p"""
    U=collections.defaultdict(float)
    for v in use:
        yb,hb=y[v].mean(),h[v].mean()
        for i in v: U[key(X[i])]+=(y[i]-yb)*(h[i]-hb)
    u=np.array(list(U.values())); T=u.sum(); se=np.sqrt((u**2).sum()); z=T/se
    f=rng.choice([-1,1],size=(n,len(u)))@u
    return T,se,z,.5*(1-erf(z/2**.5)),(1+(f>=T-1e-9).sum())/(n+1),len(u)
def shift(X,y,use,kinds,lo,hi,n=2000):
    """把政治事件表在各政权存续期内整体随机平移（首尾相接），保留两边各自的成簇"""
    j=np.array([(e['jd']+(e.get('jd2') or e['jd']))/2 for e in X]); dy=np.array([e['dyn'] for e in X])
    w=np.zeros(len(X))
    for v in use: w[v]=y[v]-y[v].mean()
    def T(sh):
        t=0
        for d,(M,a,L) in EVD.items():
            I=IDX[d]; m=np.sort(a+(M-a+(sh[d] if sh else 0))%L)
            c=np.searchsorted(m,j[I]+hi,'right')-np.searchsorted(m,j[I]+lo,'left'); t+=(w[I]*(c>0)).sum()
        return t
    EVD={};IDX={}
    for d in set(dy):
        ms=[(a+b)/2 for k in kinds for a,b in S.by[k].get(d,[])]
        if ms: a,b=D.SPAN[d]; EVD[d]=(np.array(ms),a,b-a+1); IDX[d]=np.where(dy==d)[0]
    t0=T(None); r=np.array([T({d:rng.uniform(0,EVD[d][2]) for d in EVD}) for _ in range(n)])
    return t0,r.mean(),r.std(),(1+(r>=t0-1e-9).sum())/(n+1)
def nch(H,N,k,psi):
    """非中心超几何分布（Fisher）的概率表"""
    from math import lgamma
    lo,hi=max(0,k-(N-H)),min(k,H); x=np.arange(lo,hi+1)
    lg=lambda a:np.array([lgamma(q+1) for q in np.atleast_1d(a)])
    p=-(lg(x)+lg(H-x)+lg(k-x)+lg(N-H-k+x))+x*np.log(psi); p=np.exp(p-p.max()); return x,p/p.sum()
def conv(y,h,use,psi):
    P=np.array([1.0]);off=0
    for v in use: x,p=nch(int(h[v].sum()),len(v),int(y[v].sum()),psi); P=np.convolve(P,p); off+=x[0]
    return off,P
def exact(y,h,use):
    obs=sum((y[v]*h[v]).sum() for v in use); f=lambda ps:conv(y,h,use,ps)
    def up(ps): o,P=f(ps); return P[max(0,obs-o):].sum()      # P(X>=obs)
    def lw(ps): o,P=f(ps); return P[:obs-o+1].sum()
    def mean(ps): o,P=f(ps); return o+(np.arange(len(P))*P).sum()
    def solve(fn,t,inc):
        a,b=1e-3,50.
        for _ in range(60):
            m=(a*b)**.5
            if (fn(m)<t)==inc: a=m
            else: b=m
        return (a*b)**.5
    ex=mean(1.); L=solve(up,.025,True); U=solve(lw,.025,False); U95=solve(lw,.05,False)
    def crit(al): 
        o,P=f(1.); c=P[::-1].cumsum()[::-1]; k=np.where(c<=al)[0][0]; return o+k
    def power(ps,al): c=crit(al); o,P=f(ps); return P[max(0,c-o):].sum()
    out={}
    for al in(.05,.0125): ps=solve(lambda q:power(q,al),.8,True); out[al]=(ps,mean(ps)/ex)
    n1=sum(y[v].sum() for v in use); p0=ex/n1
    fr=lambda r:(r-1)*p0/(1-p0)      # 若造假记录全部落在窗口内，占“没发生”的比例
    return dict(obs=int(obs),ex=round(ex,1),n=int(n1),p0=round(p0,3),RR=round(obs/ex,2),RR95=(round(mean(L)/ex,2),round(mean(U)/ex,2)),up95=round(mean(U95)/ex,2),mde05=round(out[.05][1],2),mdeHolm=round(out[.0125][1],2),frac_mde05=round(fr(out[.05][1]),3),frac_mdeHolm=round(fr(out[.0125][1]),3),frac_up95=round(fr(mean(U95)/ex),3))
if __name__=='__main__':
    for nm,ev in(('日食',SE),('行星',PL)):
        c=collections.Counter(ck(e) for e in ev if e['cls']=='没发生'); s=np.array(list(c.values())); print(nm,'没发生',s.sum(),'分布于',len(s),'行；最大簇',s.max(),'；≥3 条的行占',round(s[s>=3].sum()/s.sum(),2))
    T=[('日食×帝崩365',SE,['E'],0,365),('行星×帝崩365',PL,['E'],0,365),('日食×大臣90',SE,['M','D'],0,90),('行星×大臣90',PL,['M','D'],0,90)]
    for nm,ev,k,lo,hi in T:
        X,y,h,use=prep(ev,k,lo,hi); o,e,p,sd=hyper(y,h,use); b=block(X,y,h,use,3000); r=robust(X,y,h,use); s=shift(X,y,use,k,lo,hi)
        print(nm,f'原:obs{o} ex{e:.1f} p{p:.3f} sd{sd:.2f}|整行洗牌 ex{b[1]:.1f} p{b[2]:.3f} sd{b[3]:.2f} 块{b[4]}|簇稳健 z{r[2]:.2f} p{r[3]:.3f} 翻号p{r[4]:.3f} 簇{r[5]} se{r[1]:.2f}|政治表平移 p{s[3]:.3f} sd{s[2]:.2f}')
        print('   ',exact(y,h,use))
