"""本纪日食 / 无天文志史书的行星 / 荧惑守心专项：按命中行开窗，附最近的年号、年、月线索"""
import re,os,json
R='external/cm/古文原文/'
SE=re.compile(r'日有[食蚀独]之|日[食蚀]|日又食|当[食蚀]')
PLN=re.compile(r'荧惑|太白|岁星|填星|镇星|辰星|五星')
YR=re.compile(r'(?:[\u4e00-\u9fff]{2,4})?(?:元|[一二三四五六七八九十]{1,3}|二十[一二三四五六七八九]?|三十[一二三四五六七八九]?|四十[一二三四五六七八九]?|五十[一二三四五六七八九]?|六十[一二三四五六七八九]?)年')
def files(b):
    out=[]
    for d,_,fs in os.walk(R+b):
        if 'text.txt' in fs: out.append(os.path.relpath(d,R))
    def key(p):
        n=re.sub(r'\D','',p); 
        cn={c:i for i,c in enumerate('零一二三四五六七八九十')}
        s=0
        t=p.split('/')[-1]
        m=re.search(r'[一二三四五六七八九十百零]+',t)
        if m:
            x=m.group();v=0;cur=0
            for c in x:
                if c=='百': v+=(cur or 1)*100;cur=0
                elif c=='十': v+=(cur or 1)*10;cur=0
                else: cur=cn[c]
            s=v+cur
        return (p.split('/')[1] if '/' in p else '',s,p)
    return sorted(out,key=key)
def win(b,pats,rx,pre=1):
    res=[]
    for p in files(b):
        if not any(q in p for q in pats): continue
        L=open(R+p+'/text.txt',encoding='utf-8').read().split('\n')
        era='';lastyr=''
        head=' '.join(x for x in L[:3])[:90]
        first=True
        for i,l in enumerate(L,1):
            hits=list(rx.finditer(l))
            for m in hits: pass
            if hits:
                # 分句，保留含命中句及前 pre 句；行内更早的年月线索全部保留
                S=re.split(r'(?<=[。；])',l); keep=set()
                for j,s in enumerate(S):
                    if rx.search(s): keep|=set(range(max(0,j-pre),j+1))
                    elif re.search(r'[春夏秋冬闰]?[正一二三四五六七八九十]{1,2}月|年',s) and len(s)<400: keep.add(j) if YR.search(s) or re.match(r'[春夏秋冬闰，]*[正一二三四五六七八九十闰]{1,3}月',s) else None
                txt=''.join((S[j] if rx.search(S[j]) else (S[j][:26]+('…' if len(S[j])>26 else ''))) for j in sorted(keep))
                res.append((p,i,txt,lastyr,head if first else '')); first=False
            ys=[m.group() for m in YR.finditer(l)]
            if ys: lastyr=(lastyr+' '+' '.join(ys[:1]+ys[-1:]))[-60:]
    return res
def dump(cid,title,note,rs):
    with open(f'work/chunks/{cid}.txt','w',encoding='utf-8') as f:
        f.write(f'块号 {cid}\n史书 {title}\n说明 {note}\n')
        cur=None
        for p,i,t,y,h in rs:
            if p!=cur: f.write(f'\n=== 文件 {p}\n【卷首】{h}\n');cur=p
            f.write(f'（此行之前最近的年份线索：{y}）\nL{i}|{t}\n')
    print(cid,title,len(rs),sum(len(r[2]) for r in rs))
N1='这是从本纪里按“日食”命中截出的行，句中“…”是截断。只提取日食（SE）。引文必须取没有被…截断的部分。'
groups=[('B1',['史记','汉书','后汉书','三国志'],['本纪','纪','帝纪','十二本纪','书']),('B2',['晋书','宋书','南齐书','梁书','陈书','魏书','北齐书','周书','隋书'],['本纪','帝纪','纪']),('B3',['旧唐书','新唐书','旧五代史','新五代史'],['本纪','纪','后']),('B4',['宋史'],['本纪']),('B5',['辽史','金史','元史'],['本纪']),('B6',['明史'],['本纪'])]
for cid,bs,pt in groups:
    rs=[]
    for b in bs: 
        r=win(b,pt,SE); print('  ',b,len(r)); rs+=r
    dump(cid,'+'.join(bs)+' 本纪日食',N1,rs)
rs=[]
for b in ['三国志','梁书','陈书','北齐书','周书','辽史']: 
    r=win(b,[''],PLN,2);print('  ',b,len(r));rs+=r
dump('B7','无天文志诸史的行星记录','只提取行星（PS/PP/MP/MULTI）。书信议论里没有明确年份的不收；传记里能定到年的收。',rs)
SX=re.compile(r'(荧惑|火星?|火)[^。；]{0,14}(守|犯|入|在|留|逆行)[^。；，]{0,4}(心|大火)(?![腹中人意])|守心')
rs=[]
for b in ['史记','汉书','后汉书','三国志','晋书','宋书','南齐书','梁书','陈书','魏书','北齐书','周书','隋书','南史','北史','旧唐书','新唐书','旧五代史','新五代史','宋史','辽史','金史','元史','明史']:
    r=win(b,[''],SX,2);rs+=r;print('  ',b,len(r),end='')
dump('B8','荧惑守心专项（全二十四史）','只提取“荧惑/火 守、犯、入、在、留 心宿”的记录，含传记、五行志、律历志里提到的；同一件事在不同篇出现，每处都要一条。占星规则、泛论不收。',rs)
