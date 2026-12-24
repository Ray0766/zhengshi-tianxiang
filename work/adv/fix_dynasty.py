"""唱反调：按“帝或政权提示”限制同名年号的政权后重判，写 /tmp/fix/work/（不动主线文件）"""
import sys,json,collections,csv
sys.path.insert(0,'src'); import run,dedupe
ALLOW={'晋':{'西晋','东晋','桓楚','后晋'},'吴':{'孙吴'},'宋':{'刘宋','北宋','南宋'},'魏':{'曹魏','北魏','东魏','西魏'},'隋':{'隋'},'陈':{'陈','曹魏'}}
import dates as D
for nm in('months2','months'):
    def mk(f):
        def g(book,ruler,*a,**k):
            al=ALLOW.get((ruler or '-')[0]); old=D.DYN.get(book,[])
            if al and any(d in al for d in old):
                D.DYN[book]=[d for d in old if d in al]
                try: return f(book,ruler,*a,**k)
                finally: D.DYN[book]=old
            return f(book,ruler,*a,**k)
        return g
    setattr(D,nm,mk(getattr(D,nm)))
R=list(csv.DictReader(open('work/records_raw.csv',encoding='utf-8'))); n=0
for r in R:
    r['p']=run.parse(r); k=(r['ruler'] or '-')[0]; c=r['p']['cands']
    if k in ALLOW and c:
        f=[x for x in c if x[0] in ALLOW[k]]
        if f and len(f)<len(c): r['p']['cands']=f; n+=1
run.pick(R); out=[]
for r in R:
    j=run.judge_row(r); q={k:v for k,v in r.items() if k!='p'}; rec=r['p']['rec']; q.update(j); q['b1n']=rec.get('b1');q['b2n']=rec.get('b2');q['bs']=rec.get('bs');q['kind2']=rec['type']
    if q.get('dyn')=='春秋': q['month_id']='cq'+q['ruler'].replace('鲁','')[:1]+q['year']+q['month']+q['gz']
    out.append(q)
old=json.load(open('work/judged.json'))
key=lambda q:(q['cid'],q['row'],q['target'],q['quote'],q['line'],q['gz'])
o=collections.defaultdict(list)
for q in old: o[key(q)].append(q)
ch=collections.Counter()
for q in out:
    if o[key(q)]:
        p=o[key(q)].pop(0)
        if p.get('dyn')!=q.get('dyn'): ch[(p['cls'],q['cls'],p.get('dyn'),q.get('dyn'))]+=1
print('候选被限制',n,'；政权改变',sum(ch.values())); [print('  ',k,v) for k,v in ch.items()]
ev=dedupe.build(out); json.dump(out,open('work/judged.json','w'),ensure_ascii=False,default=float); json.dump(ev,open('work/events_sky.json','w'),ensure_ascii=False,default=float)
print(len(ev),collections.Counter((e['kind2']=='SE',e['cls']) for e in ev)); print('春秋',collections.Counter(e['cls'] for e in ev if e.get('dyn')=='春秋'))
