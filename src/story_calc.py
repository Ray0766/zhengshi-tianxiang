"""十个故事的计算复核：直接调 swisseph，不走主程序"""
import swisseph as swe,math,json
F=swe.FLG_MOSEPH|swe.FLG_SPEED; EQ=F|swe.FLG_EQUATORIAL
P={'日':0,'月':1,'水':2,'金':3,'火':4,'木':5,'土':6}
C={'长安':(108.94,34.31),'洛阳':(112.62,34.73),'辽东':(123.18,41.27),'建康':(118.78,32.06),'平城':(113.3,40.09),'开封':(114.35,34.79),'临安':(120.17,30.25)}
def jd(y,m,d,h=0,lon=0): return swe.julday(y,m,d,h-lon/15,swe.JUL_CAL)
def ec(t,p): return swe.calc_ut(t,P[p],F)[0][:2]
def sep(a,b):
    l1,b1,l2,b2=map(math.radians,(a[0],a[1],b[0],b[1])); return math.degrees(math.acos(min(1,math.sin(b1)*math.sin(b2)+math.cos(b1)*math.cos(b2)*math.cos(l1-l2))))
import csv,os
_H={}
for r in csv.DictReader(open('external/hygdata_v41.csv')):
    k=(r['proper'] or r['bf']).strip()
    if r['proper'] in('Antares','Spica','Regulus'): _H[r['proper']]=r
    if r['bayer'] and r['con'] and r['bayer']+r['con'] in('BetVir','Mu Gem','MuGem','TheCnc','GamCrv'): _H[r['bayer'][:3].strip()+r['con']]=r
def _rot(v,e0,e1): return v
def star(n,t):
    """HYG J2000 + 自行 → 当日平黄道（swisseph 的岁差：借 J2000 黄道系与当日黄道系的旋转矩阵）"""
    n={',beVir':'BetVir',',muGem':'MuGem',',thCnc':'TheCnc',',gaCrv':'GamCrv'}.get(n,n); r=_H[n]; T=(t-2451545)/365.25
    ra=math.radians(float(r['ra'])*15); de=math.radians(float(r['dec'])); de+=math.radians(float(r['pmdec'])/3.6e6*T); ra+=math.radians(float(r['pmra'])/3.6e6*T)/math.cos(de)
    v=[math.cos(de)*math.cos(ra),math.cos(de)*math.sin(ra),math.sin(de)]
    # 用三个行星方向（同一时刻的 J2000 赤道与当日黄道坐标）求旋转
    import numpy as np
    A=[];B=[]
    for p in (0,1,5,6,4):
        a=swe.calc_ut(t,p,F|swe.FLG_J2000|swe.FLG_EQUATORIAL|swe.FLG_NONUT)[0]; b=swe.calc_ut(t,p,F|swe.FLG_NONUT)[0]
        c=lambda x:[math.cos(math.radians(x[1]))*math.cos(math.radians(x[0])),math.cos(math.radians(x[1]))*math.sin(math.radians(x[0])),math.sin(math.radians(x[1]))]
        A.append(c(a));B.append(c(b))
    A=np.array(A);B=np.array(B); U,_,Vt=np.linalg.svd(B.T@A); M=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt; w=M@np.array(v)
    return math.degrees(math.atan2(w[1],w[0]))%360,math.degrees(math.asin(w[2]))
def ds(t): y,m,d,h=swe.revjul(t,swe.JUL_CAL); return f'{y}-{m}-{d} {h:.2f}UT'
def lt(t,lon): # 真太阳时
    e=swe.time_equ(t); e=e if isinstance(e,float) else e[0]; h=(swe.revjul(t+lon/360+e,swe.JUL_CAL)[3]); return f'{int(h)}:{int(h%1*60):02d}'
def ecl(y,m,d,c):
    lo,la=C[c]; g=(lo,la,100); r=swe.sol_eclipse_when_loc(jd(y,m,d,0,lo)-.2,g,F&~swe.FLG_SPEED); tt,at=r[1],r[2]
    mx=tt[0]; h=swe.sol_eclipse_how(mx,g,swe.FLG_MOSEPH)[1]
    print(f'日食 {y}-{m}-{d} {c}: 食甚 {ds(mx)} 真太阳时 {lt(mx,lo)} 食分 {at[0]:.3f}/{at[8]:.3f} 高度 {h[5]:.1f} 全食 {((tt[3]-tt[2])*86400 if tt[2] and tt[3] else 0):.0f}s 初亏 {lt(tt[1],lo) if tt[1] else "-"} 复圆 {lt(tt[4],lo) if tt[4] else "-"} 日出 {tt[5] and lt(tt[5],lo)} dT {swe.deltat(mx)*86400:.0f}')
if __name__=='__main__':
    print('== 前7 春'); 
    for y,m,d in ((-6,2,1),(-6,3,1),(-6,3,23),(-6,4,17),(-6,4,30)):
        t=jd(y,m,d,20,108.9); print(ds(t),'火-心宿二 %.1f'%sep(ec(t,'火'),star('Antares',t)),'火黄经 %.1f'%ec(t,'火')[0],'心宿二 %.1f'%star('Antares',t)[0],'角宿一 %.1f'%star('Spica',t)[0], '火速 %.2f'%swe.calc_ut(t,4,F)[0][3])
    print('== 前206 十月 / 前205 五月')
    for y,m,d in ((-206,11,14),(-206,12,12),(-204,5,29)):
        t=jd(y,m,d,20,108.9); L={k:round(ec(t,k)[0],1) for k in P}; v=sorted(L[k] for k in '水金火木土'); gap=max((v[(i+1)%5]-v[i])%360 for i in range(5)); print(ds(t),L,'跨度 %.1f'%(360-gap),'井宿距星 %.1f'%star(',muGem',t)[0],'鬼 %.1f'%star(',thCnc',t)[0],{k:round(sep(ec(t,k),ec(t,'日')),1) for k in '水金火木土'})
    print('== 226 火星 (离心宿二 / 离太微右执法 beVir)')
    t0=jd(225,1,1,20,112); best=min(((sep(ec(t0+i,'火'),star('Antares',t0+i)),t0+i) for i in range(400,520))); print('黄初七年正月至五月最近',round(best[0],1),ds(best[1]))
    pr=None
    for i in range(0,560,10):
        t=t0+i; x=ec(t,'火')[0]-star(',beVir',t)[0]; 
        if -12<((x+180)%360-180)<25: print('太微附近',ds(t),'火-右执法黄经差 %.1f'%((x+180)%360-180),'距日 %.0f'%sep(ec(t,'火'),ec(t,'日')))
    for a in ((-180,3,4,'长安'),(116,4,1,'辽东'),(116,4,1,'洛阳'),(454,8,10,'建康'),(1275,6,25,'临安')):
        try: ecl(*a)
        except Exception as e: print(a,e)
    print('== 464/465 轩辕'); 
    for y,m,d in ((464,10,17),(465,10,12)):
        t=jd(y,m,d,29,113); print(ds(t),'火-轩辕大星 %.1f'%sep(ec(t,'火'),star('Regulus',t)),'距日 %.0f'%sep(ec(t,'火'),ec(t,'日')))
    print('== 1099'); r=swe.lun_eclipse_when(jd(1099,11,29),swe.FLG_MOSEPH); print(ds(r[1][0]),'开封',lt(r[1][0],114.35),'食分',[round(x,3) for x in swe.lun_eclipse_how(r[1][0],(114.35,34.79,0),swe.FLG_MOSEPH)[1][:6]],'全食',(r[1][5]-r[1][4])*1440,'分')
    t=jd(1099,11,30,12,114.35); print('日月相距 %.0f'%sep(ec(t,'日'),ec(t,'月')))
    print('== 1186'); t=jd(1186,9,15,18,120); S=ec(t,'日'); print(ds(t),{k:round(sep(ec(t,k),S),1) for k in P},{k:round(ec(t,k)[0],1) for k in P},'轸距星 gaCrv %.1f'%star(',gaCrv',t)[0],'角 %.1f'%star('Spica',t)[0])
    r=swe.sol_eclipse_when_glob(jd(1186,9,14),swe.FLG_MOSEPH); print('下次朔日食?',ds(r[1][0]))
