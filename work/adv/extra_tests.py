"""唱反调：前后窗、事应、补漏、覆盖率、元年混乱。用法：在含 work/ data/ src/ 的目录下运行"""
import json,csv,sys,re,collections,numpy as np
sys.path.insert(0,'src'); sys.path.insert(0,'work/adv')
import cluster_test as C, stats as S, dates as D, swisseph as swe
SE,PL=S.SE,S.PL; J=json.load(open('work/judged.json'))
def line(nm,ev,k,lo,hi,**kw):
    X,y,h,use=C.prep(ev,k,lo,hi,**kw)
    if not use: print(nm,'无可用层');return
    b=C.block(X,y,h,use,1500); r=C.robust(X,y,h,use); q=C.exact(y,h,use); o,e,p,sd=C.hyper(y,h,use,5000)
    print(f"{nm}: 没发生命中 {int((y*h).sum())}/{y.sum()} 吻合命中 {int(((1-y)*h).sum())}/{(1-y).sum()} | obs{q['obs']} ex{q['ex']:.1f} RR{q['RR']:.2f} CI{float(q['RR95'][0]):.2f}-{float(q['RR95'][1]):.2f} | p层内{p:.3f} p整行{b[2]:.3f} p簇稳健{r[3]:.3f}")
def mo(e): return e
print('== 5 前窗/后窗（窗=记录相对事件：后=事件在记录之后；前=事件在记录之前）')
for nm,ev in(('行星',PL),('日食',SE)):
    for kn,k in(('帝崩',['E']),('大臣',['M','D'])):
        for lab,lo,hi in(('后1-365',.5,365),('前1-365',-365,-.5),('前366-730',-730,-365.5),('后366-730',365.5,730)): line(f'{nm}×{kn}{lab}',ev,k,lo,hi)
# 元年/改元
yr1=lambda e: str(e['year'])=='1'
print('== 元年记录“没发生”比例')
for nm,ev in(('行星',PL),('日食',SE)):
    X=[e for e in ev if e['cls'] in('没发生','吻合')]
    y=np.array([e['cls']=='没发生' for e in X],int); h=np.array([yr1(e) for e in X],int); g=collections.defaultdict(list)
    for i,e in enumerate(X): g[S.stratum(e)].append(i)
    use=[np.array(v) for v in g.values() if 0<y[v].sum()<len(v)]; q=C.exact(y,h,use); r=C.robust(X,y,h,use)
    print(nm,'元年',int((y*h).sum()),'/',h.sum(),'非元年',int((y*(1-h)).sum()),'/',(1-h).sum(),'RR',float(q['RR']),q['RR95'],'p簇',round(r[3],4))
line('行星×帝崩前365，剔除元年',[e for e in PL if not yr1(e)],['E'],-365,0); line('行星×帝崩后365，剔除元年',[e for e in PL if not yr1(e)],['E'],0,365)
print('== 1 大臣表只留覆盖率高的政权（≥0.8 条/年：东汉 唐 武周 后唐 后晋 北宋 金 南宋）')
G={'东汉','唐','武周','后唐','后晋','北宋','金','南宋'}
for nm,ev in(('行星',PL),('日食',SE)): line(nm+'×大臣90 高覆盖',[e for e in ev if e['dyn'] in G],['M','D'],0,90); line(nm+'×大臣90 低覆盖',[e for e in ev if e['dyn'] not in G],['M','D'],0,90)
print('== 1 补上太上皇、废帝、女主（日期凭记忆，只作敏感性）')
ADD=[('西汉',-179,8,18),('西汉',-179,11,14),('东汉',190,3,6),('东晋',386,11,23),('北魏',476,7,20),('南齐',494,12,1),('北周',557,10,15),('西魏',554,5,1),('北齐',561,10,20),('北齐',569,1,13),('北齐',577,11,1),('唐',635,6,25),('武周',705,12,16),('唐',705,12,16),('唐',716,7,13),('唐',762,5,3),('唐',806,2,11),('南宋',1135,6,4),('南宋',1187,11,9),('南宋',1194,6,28),('南宋',1200,9,17),('明',1402,7,13),('明',1457,3,14)]
sv={d:list(v) for d,v in S.by['E'].items()}
for d,a,b,c in ADD: j=swe.julday(a,b,c,12,swe.JUL_CAL); S.by['E'][d]=S.by['E'].get(d,[])+[(j,j)]
for nm,ev in(('行星',PL),('日食',SE)): line(nm+'×帝崩后365 补漏后',ev,['E'],0,365); line(nm+'×帝崩前365 补漏后',ev,['E'],-365,0)
for d in list(S.by['E']): S.by['E'][d]=sv.get(d,[])
print('== 1 分裂时期认任何同时政权的帝崩（220-589）')
al=[x for v in sv.values() for x in v]; sp={'曹魏','蜀汉','孙吴','西晋','东晋','刘宋','南齐','南梁','陈','北魏','东魏','西魏','北齐','北周'}
for d in sp: S.by['E'][d]=[x for q in sp for x in sv.get(q,[])]
for nm,ev in(('行星',PL),('日食',SE)): line(nm+'×任一政权帝崩后365',[e for e in ev if e['dyn'] in sp],['E'],0,365)
for d in list(S.by['E']): S.by['E'][d]=sv.get(d,[])
