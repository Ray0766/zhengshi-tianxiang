"""events_sky.json + judged.json → docs/records.json（一行一条）"""
import json,sys,subprocess,re
sys.path.insert(0,'src'); import engine as E,dates as D,stars as S,sites,swisseph as swe,numpy as np
J=json.load(open('work/judged.json')); EV=json.load(open('work/events_sky.json')); W=json.load(open('docs/stars.json'))
import csv
HX=sorted({h for k in S.CONS for h in S.CONS[k] if h in S.HYG}|{h for h,v in S.HYG.items() if v[4]<=4.6}|{42556},key=lambda h:(S.HYG[h][4],h)); IX={h:i for i,h in enumerate(HX)}
CL=['吻合','当时看不见','改一字就吻合','没发生','无法判断']; TY=['SE','PS','PP','MP','MULTI']; BO=['日','水星','金星','火星','木星','土星','月']
CNN='零正二三四五六七八九十'
def mon(m,lp):
    if m in('春','夏','秋','冬'): return m
    try: n=int(m)
    except: return ''
    s={1:'正',11:'十一',12:'十二'}.get(n) or E.cn(n); return ('闰' if lp=='1' else '')+s+'月'
def ynum(y):
    try:n=int(y)
    except: return ''
    return ('元' if n==1 else E.cn(n))+'年'
def dtext(q):
    era=q['era'] if q['era'] not in('-','') else ''
    ru=re.sub('（.*|\\(.*','',q['ruler']) if q['ruler']!='-' else ''
    if era: ru=''
    dn=q['daynote'] if q['daynote'] in('朔','晦','望') else ''
    return (ru+era+ynum(q['year'])+mon(q['month'],q['leap'])+(q['gz'] if q['gz']!='-' else '')+dn)
def moon(t,ref):
    f=swe.FLG_MOSEPH|swe.FLG_EQUATORIAL; r=swe.calc_ut(t,swe.MOON,f)[0]; q=swe.calc_ut(t,ref,f)[0]; return [r[0],r[1],q[0],q[1]]
REF={'日':(swe.SUN,'Sun'),'水星':(swe.MERCURY,'Mercury'),'金星':(swe.VENUS,'Venus'),'火星':(swe.MARS,'Mars'),'木星':(swe.JUPITER,'Jupiter'),'土星':(swe.SATURN,'Saturn')}
rows=[];need=[]
order=sorted(EV,key=lambda e:(e.get('jd') or 9e9,e['id']))
for n,e in enumerate(order):
    ty=e['kind2']; r=dict(i=n,c=CL.index(e['cls']),y=TY.index(ty),dt=dtext(e),bk=e['book'],lo=f"{e['path']}:L{e['line']}",q=e['quote'],v=e['verb'])
    if e.get('note') not in(None,'','-'): r['n']=e['note'][:80]
    if e.get('why'): r['w']=e['why']
    r['b']=[BO.index(x) for x in ([e['b1n'],e['b2n']] if ty!='MULTI' else e.get('bs') or []) if x in BO]
    if ty=='PS':
        r['tg']=e['target']; z=S.resolve(e['target'])
        if z: r['ts']=[IX[h] for h in z['stars'] if h in IX][:14]
    if e.get('jd'):
        cap=sites.CAP(e['dyn'],e['jd']); r['s']=E.GR.index(cap); r['g']=e['dyn']; r['j']=int(e['jd']); r['p']={'d?':'d','m1':'d'}.get(e.get('prec'),e.get('prec'))
        if e.get('jd2') and e['jd2']!=e['jd']: r['k']=int(e['jd2'])
        t=None
        if ty=='SE' and e.get('ecl') is not None:
            ec=E.ECL[e['ecl']]; ci=r['s']; r['m']=round(ec[3][0][ci],2); bi=int(np.argmax(ec[3][0]))
            if '辽东' in e['note'] and ec[3][0][E.GR.index('辽东')]>=0.02: bi=E.GR.index('辽东')
            if r['m']<0.02 and ec[3][0][bi]>=0.02: r['cp']=ci; r['s']=bi
            r['mb']=[bi,round(ec[3][0][bi],2)]
            t=ec[4][ci] if ec[3][0][ci]>0 else (ec[4][bi] if ec[3][0][bi]>0 else ec[0])
            if e['cls']=='吻合' and min(ec[3][1][ci],ec[3][2][ci],ec[3][0][ci])<0.02 and max(ec[3][0][ci],ec[3][1][ci],ec[3][2][ci])>=0.02: r['cr']=1
        else:
            t=e.get('tv') or e.get('t')
            if t is None or (e['cls'] in('没发生','改一字就吻合') and e.get('prec')=='d'): t=e['jd']+0.0
        r['t']=round(float(t),4)
        if e.get('d') is not None and ty!='SE': r['d']=round(e['d'],1)
        if e.get('fix'):
            r['f']=e['fix']; r['nf']=e.get('nfix'); fj=e['fixjd']; r['fj']=int(fj+0.5); ft=float(fj); kd=e['fix'][0]; site=E.SITE[cap]
            if ty=='SE' and kd=='日月':
                h=E.lunecl(int(fj),site); ft=h['t']; r['fm']=round(h['mag'],2)
            elif ty=='SE':
                k=int(np.argmin(np.abs(E.ET-fj))); ec=E.ECL[k]; ci=E.GR.index(sites.CAP(e['dyn'],fj)); ft=ec[4][ci]; r['fm']=round(ec[3][0][ci],2)
            elif kd=='脱字':
                h=E.moonstar(dict(tg=S.resolve(e['target'])),int(fj),int(fj),site); ft=h['t']; r['fb']=[6]; r['fd']=round(h['d'],1)
            elif kd=='星名' and '→' in e['fix'][1]:
                m={'岁':4,'填':5,'辰':1}; x,y=e['fix'][1].split('→'); r['fb']=[m[y] if q==m[x] else q for q in r['b']]
            elif kd=='星名': r['fts']=[IX[57757 if h==60129 else 60129] for h in S.resolve(e['target'])['stars']]
            r['ft']=round(float(ft),4)
        r['dT']=round(swe.deltat(r['t'])*86400)
        ref=REF['日'] if ty=='SE' or r.get('fb')==[6] else REF.get(e['b2n'] if ty=='MP' else e['b1n'],REF['日'])
        if ty in('SE','MP') or 'ft' in r: need.append([n,r['t'],r['dT'],ref[1]]+moon(r['t'],ref[0])+([r['ft']]+moon(r['ft'],ref[0]) if 'ft' in r else []))
    oth=[J[k] for k in e['members'] if k!=e['id']]
    if oth: r['o']=[[f"{q['path']}:L{q['line']}",q['quote'],dtext(q)] for q in oth[:3]]
    rows.append(r)
json.dump(need,open('work/moon_need.json','w'))
open('work/moon_off.js','w').write('''const A=require(process.cwd()+'/external/npm/package/astronomy.js'),fs=require('fs');const N=JSON.parse(fs.readFileSync('work/moon_need.json'));
const W=x=>((x+540)%360)-180;function g(b,T){return A.EquatorFromVector(A.RotateVector(A.Rotation_EQJ_EQD(T),A.GeoVector(b,T,true)))}
function f(t,dT,b,m1,m2,s1,s2){A.SetDeltaTFunction(()=>dT);const T=A.MakeTime(t-2451545),q=g('Moon',T),r=g(b,T);return[+(W(m1-q.ra*15)-W(s1-r.ra*15)).toFixed(4),+((m2-q.dec)-(s2-r.dec)).toFixed(4)]}
const o={};for(const n of N){o[n[0]]=[f(n[1],n[2],...n.slice(3,8))];if(n.length>8)o[n[0]].push(f(n[8],n[2],n[3],...n.slice(9,13)))}
fs.writeFileSync('work/moon_off.json',JSON.stringify(o))''')
subprocess.run(['node','work/moon_off.js'],check=True); O=json.load(open('work/moon_off.json'))
for r in rows:
    if str(r['i']) in O: r['mo']=O[str(r['i'])]
with open('docs/records.json','w',encoding='utf-8') as f: f.write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+'\n]')
print(len(rows)); import os; print(os.path.getsize('docs/records.json')/1e6,'MB'); print(max(abs(x) for v in O.values() for p in v for x in p))
