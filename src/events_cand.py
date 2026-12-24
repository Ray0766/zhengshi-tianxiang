"""政治事件候选：本纪逐句跟踪 年号/年/月/干支，截出含“崩、弑、罢、免、薨、下狱…”的句子"""
import re,os,sys,json,csv
sys.path.insert(0,'src'); import dates as D
R='external/cm/古文原文/'
GZ='[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]'
def files(b,pats):
    out=[]
    for d,_,fs in os.walk(R+b):
        if 'text.txt' in fs:
            p=os.path.relpath(d,R)
            if any(q in p for q in pats) : out.append(p)
    cn={c:i for i,c in enumerate('零一二三四五六七八九十')}
    def key(p):
        t=p.split('/')[-1]; m=re.search(r'[一二三四五六七八九十百零]+',t); v=cur=0
        if m:
            for c in m.group():
                if c=='百': v+=(cur or 1)*100;cur=0
                elif c=='十': v+=(cur or 1)*10;cur=0
                else: cur=cn[c]
        return (p.split('/')[1],v+cur,p)
    return sorted(out,key=key)
TI='丞相|相国|大司徒|大司空|大司马|御史大夫|太尉|司徒|司空|太傅|太保|太师|大将军|录尚书|尚书令|尚书左仆射|尚书右仆射|左仆射|右仆射|仆射|中书令|中书监|侍中|内史令|纳言|内史|左相|右相|中书侍郎|门下侍郎|同平章事|平章事|同中书门下|平章|参知政事|参政|枢密使|枢密|知枢密|左丞相|右丞相|大学士|尚书'
VB='免|罢|策|薨|卒|下狱|自杀|伏诛|诛|弃市|赐死|致仕|贬|黜|被杀|见杀|有罪|除名|伏法|坐|左迁|出为'
EMP=re.compile('崩|弑|遇害|暴疾|龙驭|升遐|大渐|不豫|晏驾|殂')
NUM='(?:元|[一二三四五六七八九十]{1,3})'
def scan(b,pats,rx):
    out=[]
    eras={}
    for d in D.DYN[b]:
        for r in D.DY[d]:
            if len(r['era'])>=2 and '（' not in r['era']: 
                for e in [r['era']]+r['alts']: eras[e]=1
    erx=re.compile('('+'|'.join(sorted(eras,key=len,reverse=True))+f')({NUM})年') if eras else None
    for p in files(b,pats):
        L=open(R+p+'/text.txt',encoding='utf-8').read().split('\n'); era='';yr='';mo='';gz=''
        for i,l in enumerate(L,1):
            m0=re.match(f'^[“《◎○ ]*({NUM})年',l)
            for s in re.split(r'(?<=[。；！？])',l):
                if erx:
                    for m in erx.finditer(s):
                        if m.start()<=6 : era,yr=m.group(1),m.group(2);mo='';gz=''
                    m=re.search(r'(?:改元|改.{1,4}年为|为)('+'|'.join(sorted(eras,key=len,reverse=True))+')(?:元年)?',s)
                    if m and ('改元' in s or '元年' in s or '改' in s): era=m.group(1);yr='元'
                m=re.match(f'^[“《◎○ ]*(?:[春夏秋冬][，,]?)?({NUM})年',s)
                if m: yr=m.group(1);mo='';gz=''
                for m in re.finditer(r'(闰?)([正一二三四五六七八九十腊]{1,2})月',s):
                    if m.start()<=14 or re.match('[，。；]',s[m.start()-1:m.start()] or ''): mo=m.group(1)+m.group(2)
                g=re.search(GZ,s[:16]); 
                if g: gz=g.group()
                elif re.search('月',s[:8]): gz=''
                if rx(s): out.append((p,i,era,yr,mo,gz,s.strip()[:90]))
    return out
CONF=[('史记',['本纪']),('汉书',['纪']),('后汉书',['本纪']),('三国志',['书']),('晋书',['帝纪']),('宋书',['本纪']),('南齐书',['本纪']),('梁书',['本纪']),('陈书',['本纪']),('魏书',['帝纪']),('北齐书',['帝纪','本纪']),('周书',['帝纪','本纪']),('隋书',['帝纪']),('旧唐书',['本纪']),('新唐书',['本纪']),('旧五代史',['后']),('新五代史',['本纪']),('宋史',['本纪']),('辽史',['本纪']),('金史',['本纪']),('元史',['本纪']),('明史',['本纪'])]
if __name__=='__main__':
    os.makedirs('work/events',exist_ok=True)
    tr=re.compile(f'({TI})[^。；]{{0,16}}({VB})|({VB})[^。；]{{0,10}}({TI})|罢$|罢。')
    n1=n2=0
    W1=open('work/events/cand_emperor.txt','w');W2={}
    for b,pt in CONF:
        r1=scan(b,pt,lambda s:EMP.search(s) and re.search('帝|上|王|太上|皇|朕',s)); r2=scan(b,pt,lambda s:tr.search(s))
        for x in r1: W1.write(f'{x[0]}|L{x[1]}|{x[2]}{x[3]}年{x[4]}月{x[5]}|{x[6]}\n')
        W2[b]=r2; n1+=len(r1);n2+=len(r2); print(b,len(r1),len(r2),end='; ')
    json.dump(W2,open('work/events/cand_min.json','w'),ensure_ascii=False)
    print('\n',n1,n2)
