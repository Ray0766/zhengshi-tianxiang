"""预计算：日食表(各城食分)、行星逐日 J2000 方向、月亮 3 小时一格的 J2000 地心矢量。单进程。"""
import swisseph as swe,numpy as np,time,json,sys
sys.path.insert(0,'src'); from sites import GRID,CAP
F=swe.FLG_MOSEPH; J0=1452000; J1=2419800   # 约前 738 — 1913
t0=time.time()
def calc_xyz(jd,body):
    return swe.calc_ut(jd,body,F|swe.FLG_J2000|swe.FLG_EQUATORIAL|swe.FLG_XYZ|swe.FLG_NONUT)[0][:3]
def calc_pol(jd,body,fl): return swe.calc_ut(jd,body,F|fl)[0]
if 'pl' in sys.argv or 'all' in sys.argv:
    N=J1-J0; A=np.zeros((N,6,3),np.float32)
    B=[swe.SUN,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN]
    for i in range(N):
        jd=J0+i   # JD=整数 → UT 12h = 中国约 19-20h
        for k,b in enumerate(B):
            v=calc_xyz(jd,b); r=(v[0]*v[0]+v[1]*v[1]+v[2]*v[2])**.5; A[i,k]=(v[0]/r,v[1]/r,v[2]/r)
    np.save('data/planets_daily.npy',A); print('planets',time.time()-t0,flush=True)
if 'moon' in sys.argv or 'all' in sys.argv:
    M=np.zeros(((J1-J0)*8,3),np.float32); AU=149597870.7/6378.137
    for i in range(len(M)):
        v=calc_xyz(J0+i/8,swe.MOON); M[i]=(v[0]*AU,v[1]*AU,v[2]*AU)
    np.save('data/moon_3h.npy',M); print('moon',time.time()-t0,flush=True)
if 'prec' in sys.argv or 'all' in sys.argv:
    # J2000 赤道 → 当日平赤道 的旋转矩阵，每年一个
    ys=np.arange(-745,1915); P=np.zeros((len(ys),3,3)); E=np.zeros(len(ys))
    for i,y in enumerate(ys):
        jd=swe.julday(int(y),7,1,0,swe.JUL_CAL if y<1582 else swe.GREG_CAL)
        fl=F|swe.FLG_XYZ|swe.FLG_NONUT|swe.FLG_TRUEPOS|swe.FLG_EQUATORIAL
        a=np.array([swe.calc(jd,b,fl|swe.FLG_J2000)[0][:3] for b in(swe.MARS,swe.JUPITER,swe.SATURN,swe.SUN,swe.VENUS,swe.URANUS)])
        b=np.array([swe.calc(jd,b,fl)[0][:3] for b in(swe.MARS,swe.JUPITER,swe.SATURN,swe.SUN,swe.VENUS,swe.URANUS)])
        a/=np.linalg.norm(a,axis=1)[:,None]; b/=np.linalg.norm(b,axis=1)[:,None]
        U,_,V=np.linalg.svd(b.T@a); P[i]=U@V; E[i]=swe.calc(jd,swe.ECL_NUT,F)[0][1]
    np.savez('data/precession.npz',years=ys,P=P,eps=E); print('prec',time.time()-t0,flush=True)
if 'ecl' in sys.argv or 'all' in sys.argv:
    def sig(y):
        return np.interp(y,[-800,-700,-200,0,500,1000,1500,1700,1950],[700,600,250,200,120,60,30,5,1])
    out=[];jd=J0*1.0; G=GRID; lat=np.radians([g[1] for g in G]); lon=np.array([g[2] for g in G])
    AU=149597870.7/6378.137; RS=696000/6378.137; RM=1737.4/6378.137
    e2=0.00669438; C=1/np.sqrt(1-e2*np.sin(lat)**2); rc=C*np.cos(lat); rs=C*(1-e2)*np.sin(lat)
    while jd<J1:
        r=swe.sol_eclipse_when_glob(jd,F); tm=r[1][0]; typ=r[0]
        if tm>=J1: break
        ts=tm+np.arange(-200,201,4)/1440
        S=np.zeros((len(ts),3));M=np.zeros((len(ts),3)); g=np.zeros(len(ts))
        fl=swe.FLG_EQUATORIAL|swe.FLG_XYZ
        for i,t in enumerate(ts):
            S[i]=np.array(calc_pol(t,swe.SUN,fl)[:3])*AU; M[i]=np.array(calc_pol(t,swe.MOON,fl)[:3])*AU; g[i]=swe.sidtime(t)*15
        y=2000+(tm-2451545)/365.25; sg=float(sig(y)); mags=[]
        for sh in (0,2*sg,-2*sg):          # ΔT 增大 → 地球转得更慢 → 恒星时偏移
            th=np.radians(g[:,None]+lon[None,:]-sh/240.0)
            O=np.stack([rc*np.cos(th),rc*np.sin(th),np.broadcast_to(rs,th.shape)],-1)
            Z=np.stack([np.cos(lat)*np.cos(th),np.cos(lat)*np.sin(th),np.broadcast_to(np.sin(lat),th.shape)],-1)
            s=S[:,None]-O; m=M[:,None]-O; ds=np.linalg.norm(s,axis=-1); dm=np.linalg.norm(m,axis=-1)
            cs=np.clip((s*m).sum(-1)/ds/dm,-1,1); sep=np.arccos(cs); a=np.arcsin(RS/ds); b=np.arcsin(RM/dm)
            mag=np.clip((a+b-sep)/(2*a),0,None); alt=np.degrees(np.arcsin((s*Z).sum(-1)/ds))
            mag=np.where(sep<abs(a-b),np.where(b>=a,(a+b-sep)/(2*a),b/a),mag)
            vis=np.where(alt>-0.6,mag,0); k=vis.argmax(0); idx=np.arange(len(G))
            mags.append((vis[k,idx],ts[k],alt[k,idx],mag.max(0)))
        out.append((tm,typ,sg,[ [round(float(x),3) for x in q[0]] for q in mags],[round(float(x),4) for x in mags[0][1]],[round(float(x),1) for x in mags[0][2]],[round(float(x),3) for x in mags[0][3]]))
        jd=tm+20
    json.dump(dict(grid=[g[0] for g in G],ecl=out),open('data/eclipses.json','w')); print('ecl',len(out),time.time()-t0,flush=True)
