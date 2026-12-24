import csv,re,sys,collections
sys.path.insert(0,'src'); import dates as D
P=list(csv.DictReader(open('work/events/political.csv')))
bad=[];n=0
for p in P:
    if p['prec']!='d': continue
    f,l=p['src'].rsplit(':L',1); l=int(l); L=open(f'external/cm/古文原文/{f}/text.txt',encoding='utf-8').read().split('\n')
    g=D.GZ60[D.gz_of(int(float(p['jd'])))]; pre='\n'.join(L[:l]); k=pre.rfind(p['text'][:12]); n+=1
    seg=pre[max(0,k-600):k]+p['text']; loc=list(re.finditer('[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]',seg))
    last=[m.group(0) for m in loc][-1:] 
    r=[x for x in D.DY.get(p['dyn'],[]) if x['jd_first']<=float(p['jd'])<=x['jd_last'] and x['status']=='S']
    if not r: r=[x for x in D.DY.get(p['dyn'],[]) if x['jd_first']<=float(p['jd'])<=x['jd_last']]
    mo=re.findall(r'(闰?)(?:(正|元|[一二三四五六七八九十]{1,3})月|月)',seg); 
    p['flag']=('干支不邻近' if g not in [m.group(0) for m in loc][-3:] else '')
    if p['flag']: bad.append((p['kind'],p['dyn'],p['who'],g,last,[(x['era'],x['year'],x['month'],x['leap']) for x in r][:1],p['src'],p['text'][:40],p['note'][:20]))
print('日级',n,'干支与原文邻近不符',len(bad)); 
for b in bad: print(b)
c=collections.Counter(p['dyn'] for p in P if p['kind']!='E')
SP={d:(b-a)/365.25 for d,(a,b) in D.SPAN.items()}
print({d:(c[d],round(SP.get(d,0)),round(c[d]/SP[d],2)) for d in SP if SP[d]>1})
for d in('西晋','东晋','隋','南梁','蜀汉','孙吴','曹魏'):
    print(d,[ (p['kind'],p['who']) for p in P if p['dyn']==d and p['kind']!='E'])
