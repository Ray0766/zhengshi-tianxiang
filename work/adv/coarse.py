"""把只有季、年的记录也放进主检验；核对荧惑守心六条有没有进主检验、有没有命中"""
import json,sys
sys.path.insert(0,'src'); sys.path.insert(0,'work/adv'); sys.argv=['x']
import stats as S; from extra_line import line
E=json.load(open('work/events_sky.json')); ok=lambda e:e.get('jd') and e['dyn'] not in('春秋','秦','楚')
PL=[e for e in E if ok(e) and e['kind2']!='SE']; SE=[e for e in E if ok(e) and e['kind2']=='SE']
line('行星×帝崩365 含季级年级',PL,['E'],0,365); line('日食×帝崩365 含季级年级',SE,['E'],0,365)
for e in E:
    if e['b1n']=='火星' and e['kind2']=='PS' and '心' in e['target'] and e['cls']=='没发生': 
        j=(e['jd']+(e.get('jd2') or e['jd']))/2; nx=min([ (a+b)/2-j for a,b in S.by['E'].get(e['dyn'],[]) if (a+b)/2>=j] or [None],key=lambda x:x if x is not None else 0)
        print(e['dyn'],e['era'],e['year'],e['month'],e['prec'],'进主检验' if S.ok(e) else '被精度剔除','命中365' if S.hit(e,['E'],0,365) else '不命中','距下一次帝崩(天)',nx)
