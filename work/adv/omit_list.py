"""补漏后表的上限与置信区间（日期凭记忆，只作敏感性）"""
import sys,io,contextlib
sys.path.insert(0,'src'); sys.path.insert(0,'work/adv'); sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): import extra_tests as T
import cluster_test as C, stats as S, swisseph as swe
for d,a,b,c in T.ADD: j=swe.julday(a,b,c,12,swe.JUL_CAL); S.by['E'][d]=S.by['E'].get(d,[])+[(j,j)]
for nm,ev in(('行星',S.PL),('日食',S.SE)):
    X,y,h,use=C.prep(ev,['E'],0,365); print(nm,{k:(float(v) if not isinstance(v,tuple) else tuple(map(float,v))) for k,v in C.exact(y,h,use).items()}); print(C.shift(X,y,use,['E'],0,365,2000))
