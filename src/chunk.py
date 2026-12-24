"""把语料切成子代理的小块。志：给全文行段；本纪：只给命中行（带前文年月线索）"""
import re,os,json,sys
R='external/cm/古文原文/'
GZ=re.compile('[甲乙丙丁戊己庚辛壬癸景巳己已][子丑寅卯辰巳午未申酉戌亥己已戍]')
PL=re.compile(r'荧惑|太白|岁星|填星|镇星|辰星|五星|[岁填镇火金木土水]|五纬|[犯掩合守入凌留]')
SE=re.compile(r'日有[食蚀独]之|日[食蚀]|日又食')
def load(p): return open(R+p+'/text.txt',encoding='utf-8').read().split('\n')
# (book, path, first,last, 说明)
SEC=[
('史记','史记/八书/天官书',113,126,''),
('汉书','汉书/志/天文志',104,155,''),
('汉书','汉书/志/五行志下之下',1,91,''),
('后汉书','后汉书/志/天文上',1,999,''),('后汉书','后汉书/志/天文中',1,999,''),('后汉书','后汉书/志/天文下',1,999,''),('后汉书','后汉书/志/五行六',1,45,''),
('晋书','晋书/志/第二章',105,211,''),('晋书','晋书/志/第三章',1,999,''),
('宋书','宋书/志/卷二十三',19,57,''),('宋书','宋书/志/卷二十四',1,999,''),('宋书','宋书/志/卷二十五',1,999,''),('宋书','宋书/志/卷二十六',1,999,''),('宋书','宋书/志/卷三十四',165,215,''),
('南齐书','南齐书/志/卷十二',3,102,''),('南齐书','南齐书/志/卷十三',5,108,''),
('魏书','魏书/志/卷一',1,120,''),('魏书','魏书/志/卷二',1,448,''),('魏书','魏书/志/卷三',1,99,''),('魏书','魏书/志/卷四',1,99,''),
('隋书','隋书/志/卷十六',49,140,''),
('旧唐书','旧唐书/志/卷十六',1,99,''),
('新唐书','新唐书/志/卷二十二',1,999,''),('新唐书','新唐书/志/卷二十三',1,999,''),
('旧五代史','旧五代史/其它/志一',1,99,''),('新五代史','新五代史/考/司天考第二',1,99,''),
('宋史','宋史/志/卷五',48,96,''),('宋史','宋史/志/卷六',3,46,'本节省略的主语都是“月”'),('宋史','宋史/志/卷八',3,220,''),('宋史','宋史/志/卷九',46,176,''),
('金史','金史/志/卷一',4,47,''),
('元史','元史/志/卷一',5,152,''),('元史','元史/志/卷二',1,99,''),
('明史','明史/志/卷二',2,237,''),
('清史稿','清史稿/志/卷十二',1,14,'只提取日食，月五星凌犯不要'),
]
if __name__=='__main__':
    tot=0
    for b,p,a,z,n in SEC:
        L=load(p);z=min(z,len(L));t='\n'.join(L[a-1:z])
        print(b,p,a,z,'chars',len(t),'ganzhi',len(GZ.findall(t)),'planetword',len(re.findall('荧惑|太白|岁星|填星|镇星|辰星',t)),'SE',len(SE.findall(t)),'月犯',len(re.findall('月[^，。；]{0,4}[犯掩奄入]',t)))
    # ---- 生成块 ----
    os.makedirs('work/chunks',exist_ok=True)
    man=[];k=0
    def emit(book,items,note,ctx):
        global k
        k+=1;cid='C%02d'%k
        with open(f'work/chunks/{cid}.txt','w',encoding='utf-8') as f:
            f.write(f'块号 {cid}\n史书 {book}\n说明 {note or "无"}\n')
            cur=None
            for p,i,l in items:
                if p!=cur:
                    f.write(f'\n=== 文件 {p}\n'); cur=p
                    if ctx.get(p): f.write(f'【前文，仅供推断年月，不提取】…{ctx[p]}\n【正文】\n')
                f.write(f'L{i}|{l}\n')
        man.append(dict(cid=cid,book=book,n=len(items),chars=sum(len(x[2]) for x in items),paths=sorted({x[0] for x in items})))
    def weight(l): return max(len(GZ.findall(l))*1.0, len(l)/45)
    LIM=230
    acc=[];w=0;ctx={};book=None;note=''
    for b,p,a,z,n in SEC:
        L=load(p);z=min(z,len(L))
        if acc and (b!=book or n!=note): emit(book,acc,note,ctx);acc=[];w=0;ctx={}
        book=b;note=n
        for i in range(a,z+1):
            l=L[i-1]
            if not l.strip(): continue
            if acc and w+weight(l)>LIM: emit(book,acc,note,ctx);acc=[];w=0;ctx={}
            if p not in ctx: ctx[p]='\n'.join(L[max(0,i-9):i-1])[-420:] if i>a else ''
            acc.append((p,i,l));w+=weight(l)
    if acc: emit(book,acc,note,ctx)
    json.dump(man,open('work/chunks/manifest.json','w'),ensure_ascii=False,indent=0)
    print(k); [print(m['cid'],m['book'],m['n'],m['chars'],m['paths']) for m in man]
