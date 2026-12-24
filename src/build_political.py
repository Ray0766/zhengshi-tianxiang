"""EV*.tsv → work/events/political.csv（kind,dyn,who,jd,jd2,prec,src）"""
import csv,re,sys,glob,collections
sys.path.insert(0,'src'); import dates as D
CN={c:i for i,c in enumerate('零一二三四五六七八九')}; CN.update({'元':1,'正':1,'腊':12,'冬':11})
def num(s):
    s=(s or '').strip()
    if not s: return None
    if s.isdigit(): return int(s)
    if '十' in s:
        a,b=s.split('十',1); return (CN.get(a,1) if a else 1)*10+(CN.get(b,0) if b else 0)
    return CN.get(s[0])
B4={'蒙古':'元史','元':'元史'}
DB={}
for b,ds in D.DYN.items():
    for d in ds: DB.setdefault(d,b)
DB.update({'西汉':'汉书','新':'汉书','东汉':'后汉书','秦':'史记'})
EMPFIX={'南宋':'宋史','北宋':'宋史'}
def months(dyn,era,y,m,lp,who):
    era=D.fix((era or '').replace('（','').replace('）','')).strip()
    era=era.replace('凤皇','凤凰')
    if era in('孝闵帝','明帝','文帝','景帝','惠帝','高后','定宗','宪宗','太宗','太祖'): who,era=era,''
    if (era in('后元','中元','前元') and dyn=='西汉') or era in('','-','前元'):
        nm=re.sub('^(秦|西汉|汉|蒙古|元|北周|西魏|周)','',who or '')
        nm=nm.replace('贵由','').replace('孝明','明')
        e2=[x for x in D.early(nm,era)]
        out=[]
        for d,en,er in e2:
            if d!=dyn and not(dyn=='西汉' and d=='西汉'): continue
            for r in D.DY[d]:
                if en in r['emperor'] and r['era']==er and r['year']==y: out.append((d,r))
        c=out
        if not c:                          # 帝号相符且年数相符的年号
            k=re.sub('^(刘宋|北宋|南宋|宋|南齐|南梁|梁|陈|北魏|隋|唐|辽|金|元|明)','',who or '')
            c=[(dyn,r) for r in D.DY[dyn] if r['year']==y and r['status']=='S' and k and (k in r['emperor'] or r['emperor'] in k)]
            if c: L=max(x[1]['jd_first'] for x in c); c=[x for x in c if L-x[1]['jd_first']<400]
    else:
        c=[(dyn,r) for r in D.byera.get((dyn,era),[]) if r['year']==y]
        if not c:
            for back in(1,2):
                p=[(dyn,r) for r in D.byera.get((dyn,era),[]) if r['year']==y-back]
                if p: return [x for x in D.civil(p[:1],back) if m and x[1]['month']==m and x[1]['leap']==lp] or ([] if m else D.civil(p[:1],back))
    if m is None: return c
    r=[x for x in c if x[1]['month']==m and x[1]['leap']==lp]
    if not r and c: r=[x for x in D.civil(c) if x[1]['month']==m and x[1]['leap']==lp]
    if not r and lp and c: r=[x for x in D.civil(c) if x[1]['leap']]
    return r
def conv(dyn,era,y,m,gz,who):
    y=num(y); ms=(m or '').replace('月',''); lp=1 if '闰' in ms else 0; mm=num(ms.replace('闰','')) if ms.replace('闰','') else None
    if y is None: return None
    c=months(dyn,era,y,mm,lp,who)
    if not c: return None
    c=[x for x in c if x[1]['status']=='S'] or c
    gz=(gz or '').strip()
    if mm is not None:
        r=c[0][1]
        for d,x in c:
            j=D.days_in(x,gz) if gz in D.GI else None
            if j: return j,j,'d'
        return r['jd_first'],r['jd_last'],'m'
    a=min(x[1]['jd_first'] for x in c);b=max(x[1]['jd_last'] for x in c)
    if gz in D.GI:
        js=[D.days_in(x,gz,0) for _,x in c]; js=[j for j in js if j]
        if len(js)==1: return js[0],js[0],'d'
    return (a,b,'y') if b-a<400 else None
cand={}
for f in glob.glob('work/events/EV?.txt'):
    for l in open(f,encoding='utf-8'):
        p=l.rstrip('\n').split('|',4)
        if len(p)==5: cand[p[0]]=p
PE={'高帝纪':'高祖','惠帝纪':'惠帝','高后纪':'高后','文帝纪':'文帝','景帝纪':'景帝','武帝纪':'武帝'}
_last={};_e=''
for k in sorted(cand,key=lambda z:(z[0],int(z[1:]))):
    m=re.match(r'^(.*?)(元|[一二三四五六七八九十]{1,3})?年',cand[k][3]); e=m.group(1) if m else ''
    if e: _e=e
    _last[k]=_e
out=[];bad=[];STR=re.compile(r'^(.*?)(元|[一二三四五六七八九十]{1,3})?年(闰?.{0,2})月(.{0,2})$')
fix=collections.OrderedDict()
for f in sorted(glob.glob('work/events/EV?.tsv')):
    for l in open(f,encoding='utf-8'):
        c=[x.strip() for x in l.rstrip('\n').split('\t')]
        if len(c)<6 or c[0] not in cand: 
            if l.strip(): bad.append(('格式',f[-7:],l[:60]))
            continue
        k,kind,dyn,who,cor,note=c[:6]; p=cand[k]; m=STR.match(p[3]); era,y,mo,gz=(m.groups() if m else ('','','',''))
        if cor not in('-',''):
            q=(cor.split('|')+['','','',''])[:4]; era,y,mo,gz=q
        dyn={'梁':'南梁','齐':'南齐','宋':'刘宋'}.get(dyn,dyn); w2=who
        for a,b in PE.items():
            if a in p[1] and kind!='E': w2=b
        r=conv(dyn,era,y,mo,gz,w2)
        if r is None and era in('','-') and _last.get(k): r=conv(dyn,_last[k],y,mo,gz,who)
        if r is None: bad.append(('日期',k,dyn,who,era,y,mo,gz)); continue
        out.append(dict(kind=kind,dyn=dyn,who=who,jd=r[0],jd2=r[1],prec=r[2],src=p[1]+':'+p[2],text=p[4][:60],note=note))
nb=0
for l in open('work/events/EV0b.tsv',encoding='utf-8'):
    c=[x.strip() for x in l.rstrip('\n').split('\t')]
    if len(c)<9 or c[6]=='未找到': continue
    dyn={'梁':'南梁','齐':'南齐','宋':'刘宋'}.get(c[0],c[0]); r=conv(dyn,c[2],c[3],c[4],c[5],c[1])
    if r is None: bad.append(('补漏日期',*c[:6])); continue
    e=dict(kind='E',dyn=dyn,who=c[1],jd=r[0],jd2=r[1],prec=r[2],src=c[7],text=c[6][:60],note=c[8])
    if '改正' in c[8] or '补漏' in c[8]:
        key=re.sub('^(秦|西汉|东汉|汉|曹魏|魏|蜀汉|孙吴|吴|西晋|东晋|晋|刘宋|宋|南齐|齐|南梁|梁|陈|北魏|北齐|北周|周|隋|唐|辽|金|元|明|蒙古)','',c[1])
        out=[o for o in out if not(o['kind']=='E' and o['dyn']==dyn and key and key in o['who'])]
        out.append(e); nb+=1
# 去重
o2=[];seen=[]
for e in sorted(out,key=lambda e:(e['kind']!='E',e['dyn'],e['jd'])):
    nm=re.sub('.*(丞相|相国|大司徒|大司空|大司马|御史大夫|太尉|司徒|司空|太傅|太保|太师|大将军|令|监|射|郎|事|政|使|密|士|书|相|丞|史|院|言)','',e['who'].split('（')[0]) or e['who']
    d=False
    for s in seen:
        if s[0]==e['dyn'] and (s[1]=='E')==(e['kind']=='E') and abs(s[2]-e['jd'])<=(70 if e['kind']!='E' else 40) and (nm in s[3] or s[4] in e['who']): d=True;break
    if d: continue
    seen.append((e['dyn'],e['kind'],e['jd'],e['who'],nm)); o2.append(e)
with open('work/events/political.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames='kind,dyn,who,jd,jd2,prec,src,text,note'.split(','));w.writeheader();w.writerows(o2)
print('输出',len(out),'去重后',len(o2),collections.Counter(e['kind'] for e in o2),'精度',collections.Counter((e['kind'],e['prec']) for e in o2),'坏',len(bad)); print(collections.Counter((e['dyn'],e['kind']) for e in o2))
for b in bad[:40]: print(b)
