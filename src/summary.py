import json,sys,collections
sys.path.insert(0,'src'); from stories_def import S as SD
R=json.load(open('docs/records.json')); CO=json.load(open('work/control.json')); ST=json.load(open('work/stats.json')); AG=json.load(open('work/agreement.json'))
CL=['吻合','当时看不见','改一字就吻合','没发生','无法判断']; n=len(R); c=collections.Counter(r['c'] for r in R); jud=n-c[4]
p=lambda a,b: round(100*a/b)
st=[]
for t,d,path,q in SD:
    m=[r for r in R if r['q'].startswith(q) and path in r['lo']] or [r for r in R if q in r['q'] and path in r['lo']] or [r for r in R if q in r['q']] or [r for r in R if any(q in o[1] for o in r.get('o',[]))]
    if not m: print('缺故事',t); continue
    st.append(dict(i=m[0]['i'],t=t,d=d))
tab=dict(CO['tab']); z=collections.Counter()
for w in CO['rows']:
    if w['type']=='SE' and w['prec']=='d' and w['book']!='清史稿': z+=collections.Counter(w['c'])
tab['SE|d']=z  # 清史稿只作校准，不进比较
def ch(k): v=tab[k]; s=sum(v.values()); return {a:100*v.get(a,0)/s for a in CL}
def ob(f): L=[r for r in R if f(r) and r['bk']!='清史稿' and r.get('j') is not None]; k=collections.Counter(r['c'] for r in L); s=sum(k.values()); return {CL[i]:100*k[i]/s for i in range(5)},s
rows=[]; det={}
for nm,f,k in (('日食，对得上',lambda r:r['y']==0 and r.get('p') in('d','bad'),'SE|d'),('行星与恒星',lambda r:r['y']==1 and r.get('p') in('d','bad'),'PS|d'),('行星相犯相合',lambda r:r['y']==2 and r.get('p') in('d','bad'),'PP|d'),('月与行星',lambda r:r['y']==3 and r.get('p') in('d','bad'),'MP|d')):
    o,s=ob(f); h=ch(k); det[nm]=(o,h,s); rows.append([nm,round(o['吻合'],1),round(h['吻合'],1),f"{o['吻合']:.0f}%",f"随机 {h['吻合']:.0f}%"])
o=det['行星与恒星']; fx=lambda z:100*z['改一字就吻合']/(z['改一字就吻合']+z['没发生']); FO,FC=fx(o[0]),fx(o[1]); rows.append(['对不上的行星记录，改一字能对上',round(FO,1),round(FC,1),f"{FO:.0f}%",f"随机 {FC:.0f}%"])
M=ST['main']; r2=[]
for k,nm in (('日食×皇帝去世365天内','日食，一年内皇帝去世'),('行星×皇帝去世365天内','行星，一年内皇帝去世'),('日食×大臣罢免或死90天内','日食，九十天内大臣罢免或死'),('行星×大臣罢免或死90天内','行星，九十天内大臣罢免或死')):
    x=M[k]; a,b=100*x['rate_pos'],100*x['rate_neg']; mx=25; r2.append([nm,round(min(100,a/mx*100),1),round(min(100,b/mx*100),1),f'{a:.0f}%',f'吻合组 {b:.0f}%'])
pm=[M[k]['holm'] for k in M]
EV=json.load(open('work/events_sky.json')); ma=[e for e in EV if e['kind2']=='PS' and e['b1n']=='火星' and e['cls']!='无法判断']; X=[e for e in ma if '心' in e['target'] and ('守' in e['verb'] or '留' in e['verb'])]; Y=[e for e in ma if e not in X]
xa,ya=sum(e['cls']=='没发生' for e in X),sum(e['cls']=='没发生' for e in Y); r2.append(['荧惑守心，没发生的比例',round(100*xa/len(X),1),round(100*ya/len(Y),1),f'{xa}/{len(X)}',f'其他火星 {100*ya/len(Y):.0f}%'])
D=dict(first=st[0]['i'],stories=st,lead=f'{n} 件天象里，{c[4]} 件证据不足、不下判断。其余 {jud} 件，{p(c[0],jud)}% 按书上的日期重算就能看见，{p(c[2],jud)}% 改一个字对得上，{p(c[1],jud)}% 发生了但当时看不见，{p(c[3],jud)}%（{c[3]} 件）原日期和一字之差都算不出来。',
 s1=dict(h='对得上不是碰巧',p='把每条记录的日期换成同一朝代的随机日子，再走一遍同样的程序，重复二十次。绿条是史书原来的日期，灰条是随机日期。',rows=rows,f='只算写明到日的记录，不含《清史稿》里用来校准的 50 条日食；日食的随机日期取朔日。最后一行说的是：对不上的记录里，有多大比例改一个字就通。随机日期也有一部分能靠改字碰上，所以“改一字”里约有一到两成是碰巧，不能都当成抄写错误。'),
 s2=dict(h='没查出假记录扎堆在政治大事前，荧惑守心是例外',p=f'如果假天象是为政治编的，“没发生”的记录应当更常出现在皇帝去世、大臣罢免之前。红条是没发生的记录里，之后确有大事的比例；灰条是吻合的记录。四项检验校正后 p 值都不低于 {min(pm):.2f}，差别在碰巧范围内。但单看荧惑守心，{len(X)} 件里有 {xa} 件没发生，隋以前那几件的原文全都挂着皇帝的死或废。',rows=r2,f='“没查出”不等于“没有”：日食要差到约两倍、行星约一倍半，才有八成把握查出来。守心比例高，说明这类记录多经过附会或改写，不能指明是谁造的假；黄一农早已指出过这一点。最后一行的条长是没发生的比例，与上面四行含义不同。'),
 how=['按原文日期和都城位置重算，天象成立，而且当时看得见。','天象成立，但在地平线下、太靠近太阳，或中国境内看不到。可能是推算出来的，不是看见的。','原日期对不上，干支、月份、年份或星名改一个字就对上了，多半是抄错；《魏书》有一整段早写一年，也算在这里。','原日期算不出，改一个字也算不出。不等于伪造：抽样复查，约六成还能找到错两处以上之类的解释。','日期或星名定不下来、差距处在两可之间，或原文自己说没看见。'],
 src='原文取自 GitHub 的 NiuTrans/Classical-Modern；历日取自 DILA 时间规范资料库（CC BY-SA 3.0）；星官取自 Stellarium 中国星空（CC BY-SA）；恒星取自 HYG 星表（CC BY-SA）。判定用 Swiss Ephemeris 的 Moshier 历表计算；页面上的星空由 Astronomy Engine 现场重算，古代月亮位置已按前者校正。日期在 1582 年以前为儒略历。')
json.dump(D,open('docs/summary.json','w'),ensure_ascii=False,indent=1); print(D['lead']); print(rows); print(r2); print([ (s['i'],s['t']) for s in st])
json.dump(dict(det={k:(v[0],v[1],v[2]) for k,v in det.items()},counts={CL[k]:v for k,v in c.items()},n=n,jud=jud),open('work/final_numbers.json','w'),ensure_ascii=False,indent=1)
