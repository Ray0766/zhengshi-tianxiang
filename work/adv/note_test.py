"""唱反调：事应检验与荧惑守心专项。写 work/adv/xin_table.tsv"""
import json,re,sys,collections,numpy as np
sys.argv0=list(sys.argv)
sys.path.insert(0,'src'); sys.path.insert(0,'work/adv')
import cluster_test as C, stats as S
from math import lgamma
E=json.load(open('work/events_sky.json')); J={q['id']:q for q in json.load(open('work/judged.json'))}
def note(e): return ';'.join(sorted({J[i]['note'] for i in e['members'] if J[i]['note'] not in('-','')}))
EMP=re.compile('(帝|上|高祖|太祖|世祖|太宗|世宗|高宗|肃宗|代宗|主)[^后;]{0,3}(崩|弑|遇害|殂|晏驾|殒)|^应:崩|大丧|国丧|弑帝|弑逆|(?<!后)崩$')
WOM=re.compile('后[^;,、]{0,2}崩|太后|皇后')
MIN=re.compile('诛|免|死|薨|卒|罢|自杀|下狱|弃市|夷灭|赐死|杀|伏法')
def grp(n):
    o=';'.join(x for x in re.split('[;；]',n) if x.startswith('应') or x.startswith('附会')); p=';'.join(x for x in re.split('[;；]',n) if x.startswith('占'))
    if o:
        if EMP.search(o): return '应:皇帝死'
        if MIN.search(o): return '应:大臣死免'
        return '应:其他'
    return '只有占' if p else '无事应'
ok=[e for e in E if S.ok(e) and e['cls'] in('没发生','吻合')]
for e in ok: e['g']=grp(note(e))
print('== 4 按事应分组的“没发生”比例')
OB=('史记','汉书','后汉书','晋书','宋书','南齐书','魏书','隋书','三国志')
for nm,f in(('行星',lambda e:e['kind2']!='SE'),('日食',lambda e:e['kind2']=='SE')):
    for sc,fb in(('全部史书',lambda e:True),('汉至隋占验型诸志',lambda e:e['book'] in OB and '/志/' in e['path'])):
        X=[e for e in ok if f(e) and fb(e)]
        for g in('应:皇帝死','应:大臣死免','应:其他','只有占','无事应'):
            Y=[e for e in X if e['g']==g]; n=len(Y); k=sum(e['cls']=='没发生' for e in Y); print(nm,sc,g,f'{k}/{n}',f'{100*k/n:.1f}%' if n else '')
def cmp(nm,X,A,B):
    X=[e for e in X if e['g'] in A+B]; y=np.array([e['cls']=='没发生' for e in X],int); h=np.array([e['g'] in A for e in X],int); d=collections.defaultdict(list)
    for i,e in enumerate(X): d[S.stratum(e)].append(i)
    use=[np.array(v) for v in d.values() if 0<y[v].sum()<len(v) and 0<h[v].sum()<len(v)]
    if not use or sum(h[v].sum() for v in use)<3 or sum(y[v].sum() for v in use)<3: print(nm,'可用层太少，不检验');return
    try: q=C.exact(y,h,use)
    except IndexError: print(nm,'可用层太少，不检验');return
    r=C.robust(X,y,h,use); b=C.block(X,y,h,use,2000)
    # 粗略比例比：组内没发生率
    a=(y*h).sum()/h.sum(); c=(y*(1-h)).sum()/(1-h).sum()
    # MH 风险比
    R=sum((y[v]*h[v]).sum()*(1-h[v]).sum()/len(v) for v in use); Q=sum((y[v]*(1-h[v])).sum()*h[v].sum()/len(v) for v in use)
    print(f"{nm}: 粗比例 {a:.3f} vs {c:.3f}；分层 MH 风险比 {R/Q:.2f}；obs{q['obs']} ex{q['ex']:.1f} 比{float(q['RR']):.2f} CI{float(q['RR95'][0]):.2f}-{float(q['RR95'][1]):.2f} p簇稳健{r[3]:.3f} p整行{b[2]:.3f}")
PLx=[e for e in ok if e['kind2']!='SE']; SEx=[e for e in ok if e['kind2']=='SE']
for nm,X in(('行星',PLx),('日食',SEx)):
    cmp(nm+' 应皇帝死 vs 其余有占/应者',X,['应:皇帝死'],['应:大臣死免','应:其他','只有占'])
    cmp(nm+' 应皇帝死或大臣死免 vs 应其他/只有占',X,['应:皇帝死','应:大臣死免'],['应:其他','只有占'])
    cmp(nm+' 应皇帝死或大臣死免 vs 无事应',X,['应:皇帝死','应:大臣死免'],['无事应'])
    cmp(nm+' 有任何应 vs 只有占',X,['应:皇帝死','应:大臣死免','应:其他'],['只有占'])
if '-v' in sys.argv0:
    import random; random.seed(2)
    for g in('应:皇帝死','应:大臣死免'): print(g,[note(e)[:40] for e in random.sample([e for e in ok if e['g']==g],25)])
# ---------------- 荧惑守心
def fisher(a,b,c,d,side='two'):
    n=a+b+c+d; r=a+b; s=a+c; lc=lambda n,k: lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)
    P={x:np.exp(lc(r,x)+lc(n-r,s-x)-lc(n,s)) for x in range(max(0,s-(n-r)),min(r,s)+1)}
    return sum(p for p in P.values() if p<=P[a]*(1+1e-9)), sum(p for x,p in P.items() if x>=a)
V=re.compile('守|在|犯|入|留'); mars=[e for e in E if e['kind2']=='PS' and e['b1n']=='火星' and V.search(e['verb'] or '')]
isx=lambda e:any('心' in (J[i]['target'] or '') for i in e['members'])
def ymd(j):
    j=int(float(j)); b=j+1524; c=int((b-122.1)/365.25); d=int(365.25*c); e=int((b-d)/30.6001); day=b-d-int(30.6001*e); m=e-1 if e<14 else e-13; y=c-4716 if m>2 else c-4715
    return f'{"前"+str(1-y) if y<1 else y}-{m:02d}-{day:02d}'
X=[e for e in mars if isx(e)]; X.sort(key=lambda e:float(e.get('jd') or 0)); 
rows=[]
for e in X: rows.append([e['id'],e['kind2'],e.get('dyn') or '-',f"{e['ruler']}{'' if e['era']=='-' else e['era']}{e['year']}年{'闰' if e['leap']=='1' else ''}{e['month']}月{e['gz']}",ymd(e['jd']) if e.get('jd') else '-',e.get('prec') or '-',e['target'],e['verb'],e['cls'],'' if e.get('d') is None else f"{e['d']:.1f}",'' if not e.get('fix') else '：'.join(e['fix']),e.get('why') or '',len(e['members']),' / '.join(sorted({J[i]['path']+':L'+J[i]['line'] for i in e['members']})),e['quote'],note(e) or '-'])
open('work/adv/xin_table.tsv','w',encoding='utf-8').write('\t'.join('id 类型 政权 史书所记日期 换算公历(儒略历) 精度 目标 动词 类别 算出最小角距(度) 改法 说明 合并条数 出处 引文 事应与备注'.split(' '))+'\n'+'\n'.join('\t'.join(str(c).replace('\t',' ') for c in r) for r in rows)+'\n')
print('== 6 荧惑守心 去重后',len(X),collections.Counter(e['cls'] for e in X)); O=[e for e in mars if not isx(e)]; print('其他火星',len(O),collections.Counter(e['cls'] for e in O))
def T(nm,X,O,pos,neg):
    a=sum(e['cls'] in pos for e in X);b=sum(e['cls'] in neg for e in X);c=sum(e['cls'] in pos for e in O);d=sum(e['cls'] in neg for e in O); t,o=fisher(a,b,c,d); print(f'{nm}: 心 {a}/{a+b}={a/(a+b):.2f} 其他 {c}/{c+d}={c/(c+d):.2f} OR {a*d/max(b*c,1):.2f} Fisher双侧p={t:.4g} 单侧p={o:.4g}')
SHOU=lambda e:'守' in e['verb'] or '留' in e['verb']
OLD=lambda e:float(e.get('jd') or 0)<swe_618
swe_618=1946800
for lab,f in(('全部动词',lambda e:True),('只“守/留”',SHOU),('只“守/留”且隋以前',lambda e:SHOU(e) and OLD(e)),('非守（犯入在）',lambda e:not SHOU(e))):
    a,b=[e for e in X if f(e)],[e for e in O if f(e)]
    T(lab+' 没发生 vs 吻合',a,b,['没发生'],['吻合']); T(lab+' 没发生+改一字 vs 吻合',a,b,['没发生','改一字就吻合'],['吻合'])
