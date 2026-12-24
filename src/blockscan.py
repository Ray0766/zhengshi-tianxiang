"""扫描成段错位：同一篇里连续记录在 ±1、±2 年或 ±1 月整体平移后吻合率陡升的段落"""
import sys,json,collections;sys.path.insert(0,'src')
import run,engine as E,dates as D,sites
R=run.load(); by=collections.OrderedDict()
def ok(rec,d,x,gz,prec):
    cap=sites.CAP(d,x['jd_first'])
    if gz: 
        j=D.days_in(x,gz)
        if not j: return 0
        g=E.geom(dict(rec,cap=cap),j,j,E.SITE[cap],prec='d')
    else: g=E.geom(dict(rec,cap=cap),x['jd_first'],x['jd_last'],E.SITE[cap],prec='m')
    return int(g['state'] in('ok','invis'))
SH=[(1,0),(-1,0),(2,0),(-2,0),(0,1),(0,-1)]
for r in R:
    p=r['p']
    if r['type']=='SE' or not p['ok'] or not p['cands'] or r['cid'][0]=='B': continue
    d,x,gz,a,b,prec=p['cands'][0]
    if x is None or prec not in('d','m','bad'): continue
    v=[ok(p['rec'],d,x,gz,prec)]
    for y,m in SH:
        if y: ms=[z for _,z in D.civil([(d,x)],y) if z['month']==x['month'] and z['leap']==x['leap']]
        else:
            L=D.DY[d]; c=[z for z in L if (z['jd_first']>x['jd_last']-3 and z['jd_first']<x['jd_last']+5)] if m>0 else [z for z in L if abs(z['jd_last']-x['jd_first']+1)<=3]; ms=c[:1]
        v.append(max([ok(p['rec'],d,z,gz,prec) for z in ms] or [0]))
    # 同一行同主语重复拆条不重复计
    by.setdefault(r['path'],[]).append((int(r['line']),r['quote'][:14],r['era']+r['year'],v))
out=[]
for path,L in by.items():
    seen=set();M=[]
    for t in L:
        if (t[0],t[1]) in seen: continue
        seen.add((t[0],t[1]));M.append(t)
    M.sort(key=lambda t:t[0]); n=len(M)
    for k,(y,m) in enumerate(SH,1):
        best=None
        for i in range(n):
            s0=s1=0
            for j in range(i,min(n,i+80)):
                s0+=M[j][3][0]; s1+=M[j][3][k]; w=j-i+1
                if w>=5 and s1/w>=0.6 and s0/w<=0.3:
                    sc=s1-s0
                    if best is None or sc>best[0]: best=(sc,i,j,s0,s1,w)
        if best and best[0]>=5: out.append((best[0],path,(y,m),M[best[1]][0],M[best[2]][0],M[best[1]][2],M[best[2]][2],f'原 {best[3]}/{best[5]} 平移后 {best[4]}/{best[5]}'))
for o in sorted(out,reverse=True): print(o)
