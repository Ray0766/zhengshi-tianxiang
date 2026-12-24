"""网页星表：Stellarium 中国星空连线涉及的星 + 5.0 等以上亮星"""
import sys,json;sys.path.insert(0,'src'); import stars as S
use={h for k in S.CONS for h in S.CONS[k] if h in S.HYG}; use|={h for h,v in S.HYG.items() if v[4]<=4.6}; use|={42556}
use=sorted(use,key=lambda h:(S.HYG[h][4],h)); ix={h:i for i,h in enumerate(use)}
st=[[round(S.HYG[h][0],3),round(S.HYG[h][1],3),round(S.HYG[h][2]),round(S.HYG[h][3]),round(S.HYG[h][4],1)] for h in use]
L=[]
for c in S._d['constellations']:
    cn=c['common_name']; n=cn.get('native') or {'Star':'星宿','Tortoise':'龟','Judging':'平'}.get(cn.get('english'),'')
    seg=[[ix[x] for x in l if x in ix] for l in c['lines']]; seg=[s for s in seg if s]
    if seg and '鸟' not in n and n not in('孔雀','异雀','火鸟','鸟喙','飞鱼','蜜蜂','海山','十字架','马尾','马腹','南船','海石','金鱼','夹白','附白','蛇首','蛇腹','蛇尾','水委','鹤','波斯','三角形','小斗'): L.append([n.split(' ')[0],seg])
json.dump(dict(st=st,ln=L,det=[ix[S.DET[x]] for x in S.XIU]),open('docs/stars.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(st),len(L))
