import json,sys,re,collections,numpy as np
sys.path.insert(0,'src'); sys.path.insert(0,'work/adv'); sys.argv=['x']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import note_test as N
import cluster_test as C, stats as S
from extra_line import line
X,O=N.X,N.O
# 手工合并：同一事件两书两个月份（元康九年 二月/六月）、同一事件两政权（424 年十月）、895 年两日
drop=set(); seen=set()
for e in X:
    y=int(2000+(float(e.get('jd') or 0)-2451545)/365.25); k={299:'299',424:'424'}.get(y)
    if k:
        if k in seen: drop.add(e['id'])
        seen.add(k)
X2=[e for e in X if e['id'] not in drop]; print('合并后',collections.Counter(e['cls'] for e in X2))
N.T('合并后 全部动词',X2,O,['没发生'],['吻合'])
co=lambda e:e.get('prec') in('m','s','y')
N.T('合并后 只比月级及更粗',[e for e in X2 if co(e)],[e for e in O if co(e)],['没发生'],['吻合'])
N.T('合并后 只比日级',[e for e in X2 if e.get('prec')=='d'],[e for e in O if e.get('prec')=='d'],['没发生'],['吻合'])
old=lambda e:N.OLD(e)
N.T('合并后 隋以前、月级及更粗',[e for e in X2 if co(e) and old(e)],[e for e in O if co(e) and old(e)],['没发生'],['吻合'])
# 分层：精度×(隋前/后)
g=collections.defaultdict(lambda:[0,0,0,0])
for s,l in((X2,0),(O,1)):
    for e in s:
        if e['cls'] in('没发生','吻合'): g[(co(e),old(e))][2*l+(e['cls']=='吻合')]+=1
R=sum(a*d/(a+b+c+d) for a,b,c,d in g.values()); Q=sum(b*c/(a+b+c+d) for a,b,c,d in g.values()); print('分层(精度×隋前后) MH OR',round(R/Q,1),dict(g))
# 剔除心宿后主检验、剔除后仍看远窗
PL=S.PL
line('行星×帝崩后365 剔除荧惑守心',[e for e in PL if not(e['b1n']=='火星' and '心' in e['target'])],['E'],0,365)
for w in(1095,1825):
    line(f'行星×帝崩后{w}',PL,['E'],0,w); line(f'日食×帝崩后{w}',S.SE,['E'],0,w)
OB=('汉书','后汉书','晋书','宋书','南齐书','魏书','隋书')
Z=[e for e in PL if e['book'] in OB]
for w in(365,1095): line(f'行星×帝崩后{w} 只汉至隋诸志',Z,['E'],0,w); line(f'行星×帝崩前{w} 只汉至隋诸志',Z,['E'],-w,0)
line('行星×大臣90 只汉至隋诸志',Z,['M','D'],0,90)
M=[e for e in PL if e['b1n']=='火星' and e['kind2']=='PS']; line('火星×帝崩后365',M,['E'],0,365); line('火星×帝崩后1095',M,['E'],0,1095)
