"""盲抽重提一致率"""
import sys,json,collections,re
sys.path.insert(0,'src'); import validate as V, run
a,_=V.run('work/ext'); b,bb=V.run('work/reext')
H=V.H; A=[dict(zip(H,x)) for x in a]; B=[dict(zip(H,x)) for x in b]
sm=sorted({r['cid'] for r in B}); A=[r for r in A if r['cid'] in sm]
def bod(r):
    x=[run.body(r['body1'])]; 
    if r['type'] in('PP','MP'): x.append(run.body(r['target']))
    if r['type']=='MULTI': x=run.multi(r['body1'],r['target'])
    return tuple(sorted(str(i) for i in x))
def tg(r): return re.sub('星$|垣|之','',r['target']) if r['type']=='PS' else ''
def key(r,lv):
    k=(r['path'],r['type'],bod(r))
    if lv==0: return k+(r['line'],r['gz'],r['month'],tg(r),r['year'])
    if lv==1: return k+(r['line'],r['gz'],r['month'])
    if lv==2: return k+(r['line'],r['gz'])
    return k+(r['line'],)
def match(A,B):
    P=[];ua=set(range(len(A)));ub=set(range(len(B)))
    for lv in(0,1,2,3):
        d=collections.defaultdict(list)
        for j in sorted(ub): d[key(B[j],lv)].append(j)
        for i in sorted(ua):
            if d[key(A[i],lv)]: j=d[key(A[i],lv)].pop(0); P.append((i,j));ua.discard(i);ub.discard(j)
    return P,ua,ub
P,ua,ub=match(A,B); n=len(P)
F={'年号':lambda r:r['era'],'年':lambda r:r['year'],'月':lambda r:(r['month'],r['leap']),'干支':lambda r:r['gz'],'类型':lambda r:r['type'],'天体':bod,'目标':tg,'动词':lambda r:r['verb']}
out=dict(块=sm,首提=len(A),重提=len(B),配对=n,召回一致率=round(2*n/(len(A)+len(B)),4)); 
for k,f in F.items(): out[k]=round(sum(f(A[i])==f(B[j]) for i,j in P)/n,4)
core=sum(all(F[k](A[i])==F[k](B[j]) for k in('年','月','干支','天体')) and (S:=1) for i,j in P); out['日期天体全同']=round(core/n,4)
# 判定层一致：两次提取各自跑判定
def jd(rows):
    for r in rows: r['p']=run.parse(r)
    run.pick(rows); return [run.judge_row(r)['cls'] for r in rows]
ja,jb=jd(A),jd(B); out['判定类别一致']=round(sum(ja[i]==jb[j] for i,j in P)/n,4)
pc=collections.defaultdict(lambda:[0,0,0])
for r in A: pc[r['cid']][0]+=1
for r in B: pc[r['cid']][1]+=1
for i,j in P: pc[A[i]['cid']][2]+=1
out['分块']={k:v for k,v in pc.items()}
json.dump(out,open('work/agreement.json','w'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False)); print('重提格式问题',len(bb))
for i in sorted(ua)[:12]: print('只在首提',A[i]['cid'],A[i]['line'],A[i]['quote'],A[i]['gz'],A[i]['body1'],A[i]['target'])
for j in sorted(ub)[:12]: print('只在重提',B[j]['cid'],B[j]['line'],B[j]['quote'],B[j]['gz'],B[j]['body1'],B[j]['target'])
