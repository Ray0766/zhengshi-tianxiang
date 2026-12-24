import json,csv,sys,urllib.parse,os
sys.path.insert(0,'src'); import swisseph as swe,engine as E,sites,re,validate as V
J=json.load(open('work/judged.json')); EV=json.load(open('work/events_sky.json'))
eid={}
order=sorted(EV,key=lambda e:(e.get('jd') or 9e9,e['id']))
for n,e in enumerate(order):
    for m in e['members']: eid[m]=(n,e['cls'])
RV={}
for f in ('work/adv/d_se_review.tsv','work/adv/d_pl_review.tsv'):
    if os.path.exists(f):
        for i,l in enumerate(open(f,encoding='utf-8')):
            c=l.rstrip('\n').split('\t')
            if i and len(c)>=3 and c[0].strip().isdigit(): RV[int(c[0])]={'K':'复核：维持','E':'复核：提取有误','C':'复核：历日有误','T':'复核：另有相似天象','F':'复核：疑预报或窜入','S':'复核：星官或阈值'}.get(c[1].strip()[:1],'')
U='https://github.com/NiuTrans/Classical-Modern/blob/4e746ea9fa99c3c0d7051c45397330bef7b0962d/'
def d(j):
    if j is None: return ''
    y,m,dd,_=swe.revjul(float(j),0 if j<2299161 else 1); return (f'{y:04d}' if y>0 else f'{y}')+f'-{m:02d}-{dd:02d}'
def ctx(q):
    l=V.lines(q['path'])[int(q['line'])-1]; i=l.find(q['quote'][:6]); 
    return l[max(0,i-30):i+len(q['quote'])+30] if i>=0 else l[:90]
H='记录号,事件号,史书,文件,行号,原文引文,原文上下文,原文链接,帝或政权提示,年号,年,月,闰月,干支,朔晦,天象类型,天体1,天体2或目标,动词,所在宿,附会事件与备注,政权,儒略日起,儒略日止,公历起(天文纪年),日期精度,本条判定,合并后事件判定,理由,最近角距(度),观测都城,都城食分,国内最大食分,改字种类,改字内容,改后公历,能对上的改法数,二次复核(AI审查)'.split(',')
TY={'SE':'日食','PS':'行星与恒星','PP':'行星与行星','MP':'月与行星','MULTI':'多星相聚'}; PR={'d':'日','m1':'日','m':'月','s':'季','y':'年','bad':'干支不合该月'}
os.makedirs('out',exist_ok=True)
with open('dataset/正史天象数据集.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(H)
    for q in J:
        n,c=eid[q['id']]; g=lambda k:'' if q.get(k) in(None,'-') else q.get(k)
        cap=sites.CAP(q['dyn'],q['jd']) if q.get('jd') else ''
        fx=q.get('fix') or ['','']
        w.writerow([q['id'],n,q['book'],'古文原文/'+q['path']+'/text.txt',q['line'],q['quote'],ctx(q),U+urllib.parse.quote('古文原文/'+q['path']+'/text.txt')+f"#L{q['line']}",g('ruler'),g('era'),g('year'),g('month'),'是' if q['leap']=='1' else '',g('gz'),g('daynote'),TY[q['type']],q['body1'],g('target'),g('verb'),g('place'),g('note'),g('dyn'),int(q['jd']) if q.get('jd') else '',int(q.get('jd2') or q['jd']) if q.get('jd') else '',d(q.get('jd')),PR.get(q.get('prec'),''),q['cls'],c,g('why'),round(q['d'],2) if q.get('d') is not None and q['type']!='SE' else '',cap,g('magcap') if q['type']=='SE' else '',g('mag') if q['type']=='SE' else '',fx[0],fx[1],d(q.get('fixjd')),g('nfix'),RV.get(q['id'],'')])
P=list(csv.DictReader(open('work/events/political.csv')))
with open('dataset/政治事件表.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow('类别,政权,人物,公历起(天文纪年),儒略日起,儒略日止,日期精度,出处,原句,备注'.split(','))
    for p in P: w.writerow([{'E':'皇帝去世','M':'大臣罢免','D':'大臣在任去世'}[p['kind']],p['dyn'],p['who'],d(float(p['jd'])),p['jd'],p['jd2'],PR[p['prec']],p['src'],p['text'],'' if p['note']=='-' else p['note']])
print(len(J),len(P),os.path.getsize('dataset/正史天象数据集.csv')/1e6,'MB'); print(len(RV),'条带复核')
