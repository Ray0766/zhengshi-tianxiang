"""历日换算：史书+帝号+年号+年月+干支 → JDN 区间与精度"""
import csv,re,collections
ST='甲乙丙丁戊己庚辛壬癸';BR='子丑寅卯辰巳午未申酉戌亥'
GZ60=[ST[i%10]+BR[i%12] for i in range(60)]; GI={g:i for i,g in enumerate(GZ60)}
def gz_of(j): return (j+49)%60
def fix(e): return e.replace('干','乾') if e else e
DYN={'史记':['秦','楚','西汉'],'汉书':['西汉','新','秦'],'后汉书':['东汉','新','西汉'],'三国志':['曹魏','蜀汉','孙吴','东汉'],
'晋书':['西晋','东晋','曹魏','孙吴','蜀汉','桓楚'],'宋书':['刘宋','东晋','西晋','曹魏','孙吴','蜀汉','桓楚','东汉'],'南齐书':['南齐','刘宋'],'梁书':['南梁','南齐'],'陈书':['陈','南梁'],
'魏书':['北魏','东魏','西魏','代'],'北齐书':['北齐','东魏','北魏'],'周书':['北周','西魏','北魏'],'隋书':['隋','北周','北齐','陈','南梁','东魏','西魏'],
'南史':['南梁','陈','南齐','刘宋','东晋'],'北史':['北魏','北齐','北周','隋','东魏','西魏'],'旧唐书':['唐','武周','隋'],'新唐书':['唐','武周','隋'],
'旧五代史':['后梁','后唐','后晋','后汉','后周','唐'],'新五代史':['后梁','后唐','后晋','后汉','后周','唐'],'宋史':['北宋','南宋'],'辽史':['辽'],'金史':['金','辽'],'元史':['元','蒙古'],'明史':['明','元'],'清史稿':['清','后金']}
RUL=[('吴','孙吴'),('孙皓','孙吴'),('蜀','蜀汉'),('刘禅','蜀汉'),('北魏','北魏'),('东魏','东魏'),('西魏','西魏'),('北齐','北齐'),('北周','北周'),('后周','后周'),('后梁','后梁'),('后唐','后唐'),('后晋','后晋'),('后汉','后汉'),
('曹魏','曹魏'),('刘宋','刘宋'),('南齐','南齐'),('梁','南梁'),('陈','陈'),('齐','北齐'),('周','北周'),('隋','隋'),('东晋','东晋'),('西晋','西晋'),('王莽','新'),('更始','西汉'),('桓玄','桓楚')]
M=[];byera=collections.defaultdict(list);DY=collections.defaultdict(list)
for r in csv.DictReader(open('data/calendar_months.csv',encoding='utf-8')):
    r['era']=fix(r['era']);r['alts']=[fix(x) for x in r['era_alt'].split('|')] if r['era_alt'] else []
    if r['era']=='始建':r['alts'].append('建始')
    if r['era']=='寿昌':r['alts'].append('寿隆')
    if r['era']=='大和':r['alts'].append('太和')
    if r['era']=='建武中元':r['alts']+=['中元','建武']
    for k in('year','month','leap','jd_first','jd_last','start_from'):r[k]=int(r[k])
    if r['jd_last']>2419500 and r['dynasty'] not in('清','民国'): continue
    r['leap']=1 if r['leap'] else 0
    M.append(r);DY[r['dynasty']].append(r)
    for e in {r['era'],*r['alts']}: byera[(r['dynasty'],e)].append(r)
for v in DY.values():
    v.sort(key=lambda r:r['jd_first'])
    # 变更 3a：改元或换帝把同一个月劈成几段，先并回整月
    g=collections.defaultdict(list)
    for r in v: g[(r['year_gz'],r['month'],r['leap'])].append(r)
    for rs in g.values():
        cl=[]
        for r in rs:
            if cl and r['jd_first']-cl[-1][-1]['jd_last']<=2 and max(r['jd_last'],cl[-1][-1]['jd_last'])-cl[-1][0]['jd_first']<=31: cl[-1].append(r)
            elif cl and r['jd_first']<=cl[-1][-1]['jd_last']: cl[-1].append(r)
            else: cl.append([r])
        for c in cl:
            a,b=min(x['jd_first'] for x in c),max(x['jd_last'] for x in c)
            if b-a<=31:
                for x in c: x['jd_first'],x['jd_last']=a,b
SPAN={d:(min(x['jd_first'] for x in v if x['status']=='S' or d in('新','西汉','后晋')),max(x['jd_last'] for x in v if x['status']=='S')) for d,v in DY.items()}
NOERA='（无年号）'
def early(ruler,era,book=None):
    """无年号时期：返回 (政权, 帝名片段, 年号)"""
    s=(ruler or '')+'|'+(era or '')
    t=s.replace('孝','').replace('前元','')
    if '始皇' in s: return [('秦','始皇',NOERA)]
    if '二世' in s: return [('秦','二世',NOERA)]
    if '高祖' in s or '高帝' in s or '高皇' in s or s in('汉|-','汉元|-'): return [('西汉','高祖',NOERA)]
    if '惠' in s: return [('西汉','惠帝',NOERA)]
    if '高后' in s or '吕后' in s or '吕太后' in s or '高皇后' in s: return [('西汉','吕后',NOERA)]
    if '文' in s: return [('西汉','文帝','（后元）' if '后' in (era or '')+(ruler or '') else NOERA)]
    if '景' in s: return [('西汉','景帝','（中元）' if '中' in s else('（后元）' if '后' in s else NOERA))]
    if '武' in s and '后' in s: return [('西汉','武帝','（后元）')]
    if book=='辽史': return [('辽',k,NOERA) for k in ('太祖',) if k in s]
    if '宪宗' in s: return [('蒙古','宪宗',NOERA)]
    if '太祖' in s: return [('蒙古','太祖',NOERA)]
    if '太宗' in s: return [('蒙古','太宗',NOERA)]
    if '定宗' in s: return [('蒙古','定宗',NOERA)]
    if '孝闵' in s or '闵帝' in s: return [('北周','孝闵帝',NOERA)]
    if '明帝' in s: return [('北周','明帝',NOERA)]
    if '更始' in s: return [('西汉','更始','更始')]
    return []
LU={'隐':-721,'桓':-710,'庄':-692,'闵':-660,'僖':-658,'釐':-658,'文':-625,'宣':-607,'成':-589,'襄':-571,'昭':-540,'定':-508,'哀':-493}  # 元年的天文年
ALLOW={'晋':{'西晋','东晋','桓楚','后晋'},'吴':{'孙吴'},'宋':{'刘宋','北宋','南宋'},'魏':{'曹魏','北魏','东魏','西魏'},'隋':{'隋'},'陈':{'陈'},'齐':{'南齐','北齐'},'梁':{'南梁','后梁'},'周':{'北周','后周','武周'},'唐':{'唐','武周','后唐'},'汉':{'西汉','东汉','后汉','蜀汉'},'蜀':{'蜀汉'},'明':{'明'},'金':{'金'},'辽':{'辽'},'元':{'元','蒙古'}}
CN2={'北魏','东魏','西魏','北齐','北周','后周','后梁','后唐','后晋','后汉','曹魏','孙吴','蜀汉','西晋','东晋','刘宋','南齐','南梁'}
def allow(ruler,dys):
    """变更 3b：按帝号前缀限制同名年号的政权"""
    r=(ruler or '').strip('-'); 
    if r[:2] in CN2: al={r[:2]}
    elif r.startswith(('明帝','明元','元帝','明宗')): return dys
    else: al=ALLOW.get(r[:1])
    k=[d for d in dys if al and d in al]
    return k or dys
def months(book,ruler,era,year,month=None,leap=0):
    """返回候选月记录列表（按政权顺序）"""
    out=[]; era=fix(era or '').replace('前元','').strip('-') ; ruler=(ruler or '').strip('-')
    dys=allow(ruler,DYN.get(book,[])); hint=None
    for k,v in RUL:
        if k in ruler and (v in dys or v in('更始',)): hint=v;break
    order=([hint] if hint else [])+[d for d in dys if d!=hint]
    if era and '无年号' not in era and not(era in('后元','中元','前元') and book in('史记','汉书')) and not re.fullmatch('(孝)?(闵|明|文|景|惠|武)帝|高祖|太祖|太宗|定宗|宪宗|高后|始皇|二世',era) and not (book in('史记','汉书') and re.search('孝|[文景]帝|高|惠',era)):
        for d in order:
            for r in byera.get((d,era),[]):
                if r['year']==year: out.append((d,r))
        prim=[x for x in out if x[1]['era']==era]
        if prim: out=prim
        if not out:
            for d in order:                       # 年号写法略有出入
                for (dd,e),v in byera.items():
                    if dd==d and e and era and (e in era or era in e) and len(e)>=2:
                        out+=[(d,r) for r in v if r['year']==year]
        if hint and any(d==hint for d,_ in out): out=[x for x in out if x[0]==hint]
        elif len({d for d,_ in out})>1 and ruler:      # 变更 3b 续：帝号对得上的政权优先
            nm=re.sub('^(魏|晋|宋|齐|梁|陈|隋|唐|吴|蜀|汉|北魏|曹魏)','',ruler); ds={d for d,r in out if len(nm)>=2 and (nm in r['emperor'] or r['emperor'] in nm)}
            if len(ds)==1: out=[x for x in out if x[0] in ds]
    else:
        for d,en,er in early(ruler,era,book):
            for r in DY[d]:
                if en in r['emperor'] and r['era']==er and r['year']==year: out.append((d,r))
    if not out: return []
    def mm(r):
        if month is None: return True
        if 1973369<=r['jd_first']<=1977250:      # 武周子正
            ok={-1:12,-2:1}.get(r['month'],r['month'])==month or (month==11 and r['month']==1 )
            return ok
        return r['month']==month and (r['leap']==leap)
    o2=[x for x in out if mm(x[1])]
    seen=set();res=[]
    for d,r in o2:
        k=(d,r['jd_first'])
        if k not in seen: seen.add(k);res.append((d,r))
    return res
def civil(ms,shift=0):
    """同一民用年（同岁次干支）里该政权的全部月份"""
    out=[];seen=set()
    for d,r in ms:
        yg=GZ60[(GI[r['year_gz']]+shift)%60] if r['year_gz'] in GI else None
        for x in DY[d]:
            if x['year_gz']==yg and abs(x['jd_first']-r['jd_first']-shift*365)<420 and x['jd_first'] not in seen: seen.add(x['jd_first']);out.append((d,x))
    return out
def months2(book,ruler,era,y,m,lp):
    ms=months(book,ruler,era,y,m,lp)
    if ms: return ms
    # 改元当年、改元前月份；或沿用旧年号
    allm=months(book,ruler,era,y,None); c=civil(allm)
    if not c:
        for back in(1,2):
            b=months(book,ruler,era,y-back,None) if y>back else []
            if b: c=civil(b[:1],back);break
    r=[x for x in c if x[1]['month']==m and x[1]['leap']==lp]
    if r: return r
    if lp: r=[x for x in c if x[1]['leap'] and abs(x[1]['month']-m)<=1]   # 闰月位置史书与历表差一月
    return r
def days_in(r,gz,slack=1):
    """月内干支日（容许朔日差 slack 天）"""
    g=GI[gz]; a=r['jd_first']-slack; j=a+((g-gz_of(a))%60)
    return j if j<=r['jd_last']+slack else None
