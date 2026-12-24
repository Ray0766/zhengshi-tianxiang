import csv,random,sys,os,re
sys.path.insert(0,'src'); import dates as D
P=list(csv.DictReader(open('work/events/political.csv')))
random.seed(7); S=random.sample(P,30)
def cal(j,dyn):
    o=[f"{r['era']}{r['year']}年{'闰' if r['leap'] else ''}{r['month']}月{D.GZ60[D.gz_of(int(j))]}" for r in D.DY.get(dyn,[]) if r['jd_first']<=j<=r['jd_last'] and r['status']=='S']
    return '/'.join(o) or '?'
for i,p in enumerate(S,1):
    f,l=p['src'].rsplit(':L',1); l=int(l); fn=f'external/cm/古文原文/{f}/text.txt'
    L=open(fn,encoding='utf-8').read().split('\n')
    t=p['text']; pre=''.join(L[:l]); k=pre.rfind(t[:12]); seg=pre[:k]
    ys=list(re.finditer(r'([\u4e00-\u9fff]{0,4}(元|[一二三四五六七八九十]{1,3})年)(春|夏|秋|冬|正|二|三|四|五|六|七|八|九|十|闰|，|辛|壬|甲|乙|丙|丁|戊|己|庚|癸)',seg))
    ms=list(re.finditer(r'(闰?(正|元|[一二三四五六七八九十]{1,2})月)',seg))
    gs=list(re.finditer('[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]',seg))
    print(f"#{i} {p['kind']} {p['dyn']} {p['who']} {p['prec']} | 表:{cal(float(p['jd']),p['dyn'])}..{cal(float(p['jd2']),p['dyn']) if p['prec']!='d' else ''} | 年标:{[y.group(1) for y in ys[-2:]]} 月标:{[m.group(1) for m in ms[-2:]]} 日标:{[g.group(0) for g in gs[-2:]]} | {t[:50]} |note={p['note']}")
