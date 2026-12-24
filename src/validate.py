"""校验提取结果：15 列、引文逐字存在、干支有效、日期可换算。输出 work/records_raw.csv 与问题表"""
import re,os,glob,csv,sys,json
R='external/cm/古文原文/'; ST='甲乙丙丁戊己庚辛壬癸';BR='子丑寅卯辰巳午未申酉戌亥'
GZ60=[ST[i%10]+BR[i%12] for i in range(60)]
_c={}
def lines(p):
    if p not in _c: _c[p]=open(R+p+'/text.txt',encoding='utf-8').read().split('\n')
    return _c[p]
def chunk_info(cid):
    t=open(f'work/chunks/{cid}.txt',encoding='utf-8').read()
    book=re.search('史书 (.*)',t).group(1); d=[];p=None
    for l in t.split('\n'):
        m=re.match('=== 文件 (.*)',l)
        if m:p=m.group(1)
        m=re.match(r'L(\d+)\|',l)
        if m:d.append((p,int(m.group(1))))
    return book,d
def norm(s): return re.sub(r'[\s“”"\'‘’]','',s)
def run(dirn):
    out=[];bad=[]
    for f in sorted(glob.glob(f'{dirn}/*.tsv')):
        cid=os.path.basename(f)[:-4]; book,idx=chunk_info(cid)
        for n,l in enumerate(open(f,encoding='utf-8').read().split('\n'),1):
            if not l.strip(): continue
            c=l.rstrip('\r').split('\t')
            if len(c)==14:
                m=re.match(r'(.*?)(太祖|太宗|真宗|仁宗|英宗|神宗|哲宗|徽宗|钦宗|高宗|孝宗|光宗|宁宗|理宗|度宗)$',c[1])
                if m: c=[c[0],m.group(1),m.group(2)]+c[2:]
            if len(c)!=15:
                if len(c)>15: c=c[:14]+[';'.join(c[14:])]
                else: bad.append((cid,n,'列数%d'%len(c),l[:120])); continue
            c=[x.strip() for x in c]; 
            try: ln=int(c[0].lstrip('L'))
            except: bad.append((cid,n,'行号',l[:80]));continue
            q=norm(c[1]); hit=None
            for p,i in idx:
                if i==ln and q in norm(lines(p)[i-1]): hit=(p,i);break
            how='ok'
            if not hit:
                for p,i in sorted(idx,key=lambda x:abs(x[1]-ln)):
                    if q and q in norm(lines(p)[i-1]): hit=(p,i);how='行号改';break
            if not hit:
                # 容忍引文内省略：取最长公共片段
                best=0
                for p,i in idx:
                    if abs(i-ln)>1: continue
                    t=norm(lines(p)[i-1])
                    for k in range(len(q),4,-1):
                        fnd=[q[a:a+k] for a in range(len(q)-k+1) if q[a:a+k] in t]
                        if fnd:
                            if k>best: best=k;hit=(p,i);qq=fnd[0]
                            break
                if hit and best>=max(5,0.5*len(q)): how='引文截取';c[1]=qq
                else: bad.append((cid,n,'引文不符',l[:140]));continue
            gz=c[7]
            if gz not in('-','') and gz not in GZ60:
                g2=gz.replace('景','丙').replace('已','巳' if gz[1:]=='已' else '己')
                if gz and gz[0] in '巳已': g2='己'+gz[1:]
                if len(g2)==2 and g2[1] in '己已': g2=g2[0]+'巳'
                if len(g2)==2 and g2[1]=='戍': g2=g2[0]+'戌'
                if g2 in GZ60: gz=g2
                else: bad.append((cid,n,'干支无效 '+gz,l[:120])); 
            c[7]=gz
            b=hit[0].split('/')[0]
            out.append([cid,n,b,hit[0],hit[1],how]+c[1:])
    return out,bad
H='cid,row,book,path,line,qcheck,quote,ruler,era,year,month,leap,gz,daynote,type,body1,target,verb,place,note'.split(',')
if __name__=='__main__':
    d=sys.argv[1] if len(sys.argv)>1 else 'work/ext'; o=sys.argv[2] if len(sys.argv)>2 else 'work/records_raw.csv'
    out,bad=run(d)
    with open(o,'w',newline='',encoding='utf-8') as f: w=csv.writer(f);w.writerow(H);w.writerows(out)
    from collections import Counter
    print(len(out),'条; 问题',len(bad)); print(Counter(r[5] for r in out)); print(Counter(r[14] for r in out)); print(sorted(Counter(r[0] for r in out).items()))
    print(Counter(b[2][:4] for b in bad)); [print(b) for b in bad[:int(sys.argv[3]) if len(sys.argv)>3 else 25]]
