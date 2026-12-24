"""星官名 → 星表成员（HIP）/ 宿的赤经范围 / 垣的多边形"""
import json,csv,re,math,numpy as np
_d=json.load(open('data/stellarium_chinese.json'))
CONS={}
for c in _d['constellations']:
    cn=c.get('common_name',{}); n=cn.get('native') or {'Star':'星宿','Tortoise':'龟','Judging':'平'}.get(cn.get('english'),cn.get('english'))
    CONS.setdefault(n,set()).update(x for l in c['lines'] for x in l if isinstance(x,int))
HYG={}
for r in csv.DictReader(open('external/hygdata_v41.csv')):
    if r['hip']: HYG[int(r['hip'])]=(float(r['ra'])*15,float(r['dec']),float(r['pmra'] or 0),float(r['pmdec'] or 0),float(r['mag']),r['bf'] or r['proper'])
def vec(h,year):
    ra,de,pa,pd,_,_=HYG[h]; T=year-2000
    a,d=math.radians(ra),math.radians(de)
    v=np.array([math.cos(d)*math.cos(a),math.cos(d)*math.sin(a),math.sin(d)])
    e=np.array([-math.sin(a),math.cos(a),0]);n=np.array([-math.sin(d)*math.cos(a),-math.sin(d)*math.sin(a),math.cos(d)])
    v=v+(e*pa+n*pd)*T/1000/3600*math.pi/180
    return v/np.linalg.norm(v)
XIU=['角','亢','氐','房','心','尾','箕','斗','牛','女','虚','危','室','壁','奎','娄','胃','昴','毕','觜','参','井','鬼','柳','星','张','翼','轸']
DET=dict(zip(XIU,[65474,69427,72622,78265,80112,82514,88635,92041,100345,102618,106278,109074,113963,1067,3693,8903,12719,17499,20889,26207,25930,30343,41822,42313,46390,48356,53740,59803]))
XA={'南斗':'斗','牵牛':'牛','婺女':'女','须女':'女','营室':'室','东壁':'壁','东井':'井','舆鬼':'鬼','七星':'星','昂':'昴','觜觿':'觜','觜嶲':'觜','觜雟':'觜','参伐':'参','虚宿':'虚','東井':'井','抵':'氐','氏':'氐','底':'氐','奎宿':'奎','輿鬼':'鬼','与鬼':'鬼','柳宿':'柳','天驷':'房'}
def con(n):
    if n in CONS: return sorted(CONS[n])
    for k in CONS:
        if k.split(' ')[0]==n: return sorted(CONS[k])
    return []
JISHI=[42556,42673]       # 鬼宿星团（ε Cnc 代表积尸气）
GUI=[41822,41909,42806,42911]
ALDE=21421
ONE={ # 单星
'左执法':[60129],'右执法':[57757],'西上将':[55434],'西次将':[55642],'西次相':[54879],'西上相':[54872],'东上相':[61941],'东次相':[63090],'东次将':[63608],'东上将':[64241],
'轩辕大星':[49669],'女主':[49669],'轩辕夫人':[50583],'少民':[51624],'左民':[51624],'轩辕御女':[49637,49669,47508],'心大星':[80763],'心前星':[80112],'心后星':[81266],
'毕大星':[ALDE],'毕赤星':[ALDE],'左角':[65474],'右角':[66249],'角距':[65474],'天关':[26451],'进贤':[63414,64238],'谒者':[60172],'键闭':[79374],'狼':[32349],'老人':[30438],'大角':[69673],'北落':[113368],
'月星':[19038],'日星':[76880],'积薪':[37740,39780],'附耳':[21683,21421],'天狼':[32349],'神宫':[],'虎贲':[54951],'郎将':[62763],'斗距':[92041],'牛大星':[100345],'织女':[91262],'房距':[78265],'井距':[30343],'鬼距':[41822],'亢距':[69427],'氐距':[72622],'毕距':[20889],'昴距':[17499],'尾距':[82514],'箕距':[88635],'女距':[102618],'虚距':[106278],'危距':[109074],'室距':[113963],'壁距':[1067],'奎距':[3693],'娄距':[8903],'胃距':[12719],'柳距':[42313],'星距':[46390],'张距':[48356],'翼距':[53740],'轸距':[59803],'心距':[80112],'参距':[25930],'觜距':[26207]}
WALL=[57757,55434,55642,54879,54872,64241,63608,63090,61941,60129]  # 太微垣多边形
TIANSHI=[78072,77622,77070,79593,79882,81377,84012,86263,88048,92946,93747,87808,84379,80816,80170]
ALIAS=[('壁垒阵|垒壁阵|垒壁|壁垒|垒阵|壁阵|垒辟阵|叠壁阵|壁叠阵','垒壁阵'),('羽林|午林|羽林军|天军','羽林军'),('楗闭|键闭|健闭|鍵閉','=键闭'),('钩钤|鉤鈐|钩铃|钩钤','钩钤'),
('进贤|进肾','=进贤'),('天尊|天樽|天鐏|天尊','天樽'),('诸王|诸侯王','诸王'),('哭泣','哭+泣'),('哭','哭'),('泣','泣'),('天籥|天钥|天龠|天锁','天籥'),('天江','天江'),('天关|关星','=天关'),('五诸侯|诸侯','五诸侯'),('少微','少微'),('灵台','灵台'),('长垣','长垣'),('明堂','明堂'),
('谒者','=谒者'),('内屏|^屏','内屏'),('外屏','外屏'),('东咸','东咸'),('西咸','西咸'),('^罚','罚'),('天街|天衢','天街'),('天阴','天阴'),('天高','天高'),('天廪','天廪'),('天囷|天囤','天囷'),('天苑','天苑'),('天仓','天仓'),('司怪','司怪'),
('积薪','=积薪'),('水位','水位'),('^爟|权星|爟星','爟'),('平道','平道'),('天门','天门'),('折威','折威'),('天田','天田+天田2'),('罗堰','罗堰'),('十二国|诸国|秦星|^秦|^代|代星|^赵|^周星|^越|^晋星|^楚','十二国'),('云雨','云雨'),('雷电','雷电'),('霹雳','霹雳'),('左更','左更'),('右更','右更'),
('砺石','砺石'),('卷舌','卷舌'),('天狗','天狗'),('狗国','狗国'),('^狗','狗'),('天渊','天渊'),('^鳖','鳖'),('天鸡','天鸡'),('天垒|天壘','天垒城'),('坟墓','坟墓'),('盖屋','盖屋'),('虚梁','虚梁'),('酒旗','酒旗'),('三公','三公'),('九卿','九卿'),('从官','从官'),('日星|^日$','=日星'),('月星|^月$','=月星'),
('阵车|陈车','阵车'),('天庙','天庙'),('九坎','九坎'),('北落','=北落'),('狼','=狼'),('老人','=老人'),('大角','=大角'),('匏瓜|瓠瓜','瓠瓜'),('咸池','咸池'),('天潢','天潢'),('五车','五车'),('三台|三能|台星','三台'),('文昌','文昌'),('北斗','北斗'),('北河','北河'),('南河','南河'),('织女','=织女'),('天津','天津'),
('贯索','贯索'),('紫微|紫宫|紫垣','紫微'),('河鼓','河鼓'),('天船','天船'),('大陵','大陵'),('九游|九斿','九斿'),('参旗','参旗'),('天节','天节'),('离宫','离宫'),('土公','土公'),('亢池','亢池'),('虎贲','=虎贲'),('郎将','=郎将'),('郎位','郎位'),('天溷','天溷'),('军门','军门'),('内平','内平'),('天谗','天谗'),('积水','积水'),('天社','天社'),('司命','司命'),('司禄','司禄'),('司危','司危'),('司非','司非'),('左旗','左旗'),('右旗','右旗'),('幸臣','幸臣'),('太子','=太子'),('傅说','傅说'),('^鱼','鱼'),('农丈人','农丈人'),('天辐','天辐'),('天乳','天乳'),('阳门','阳门'),('^衡','衡'),('糠','糠'),('杵','杵')]
def resolve(name):
    """返回 dict(stars=[HIP], xiu=[宿], poly=None|'太微'|'天市', kind) 或 None"""
    s=re.sub(r'[（(].*?[)）]','',name or '').strip().replace('鍵','键')
    s=s.replace('太微垣','太微').replace('太微宫','太微').replace('微垣','微')
    if s in('','-'): return None
    t=s
    # 太微垣
    if re.search('帝座|帝坐',t) : 
        if '天市' in t: return dict(stars=[84345],xiu=[],poly=None,kind='star')
        return dict(stars=con('五帝座'),xiu=[],poly=None,kind='asterism')
    m=re.search('左执法|右执法',t)
    if m: return dict(stars=ONE[m.group()],xiu=[],poly=None,kind='star')
    if '执法' in t: return dict(stars=[60129,57757],xiu=[],poly=None,kind='star')
    if not re.search('房|轩辕|箕|斗|心|井|毕|氐|羽|宿',t):
        for k in('上将','次将','次相','上相'):
            if k in t:
                e='东' in t or '左' in t; w='西' in t or '右' in t
                c=(['东'+k] if e else ['西'+k] if w else ['西'+k,'东'+k])
                return dict(stars=[h for x in c for h in ONE[x]],xiu=[],poly=None,kind='star')
        if re.search('端门|掖门|左掖|右掖|太微|南宫|三光|西[门籓蕃藩]|东[门籓蕃藩]|天庭|外将|内相',t):
            for a,b in ALIAS:                      # 太微里的其他星官
                if re.search(a,t.replace('太微','')) and not re.search('门|蕃|籓|藩',t): break
            else:
                if re.search('端门',t): return dict(stars=[],xiu=[],poly='端门',kind='region')
                if re.search('左掖',t): return dict(stars=[],xiu=[],poly='左掖门',kind='region')
                if re.search('右掖',t): return dict(stars=[],xiu=[],poly='右掖门',kind='region')
                return dict(stars=WALL,xiu=[],poly='太微',kind='region')
    if '天市' in t: return dict(stars=con('天市右垣')+con('天市左垣'),xiu=[],poly='天市',kind='region')
    if t.startswith('权'): t=t.replace('权','轩辕')
    if '轩辕' in t or '女主' in t or '少民' in t or '左民' in t or '御女' in t:
        if '少微' in t: return dict(stars=con('少微'),xiu=[],poly=None,kind='asterism')
        if re.search('少民|左民',t): return dict(stars=[51624],xiu=[],poly=None,kind='star')
        if '御女' in t: return dict(stars=ONE['轩辕御女'],xiu=[],poly=None,kind='star')
        if re.search('大星|女主|中大|后星|第一大',t): return dict(stars=[49669],xiu=[],poly=None,kind='star')
        return dict(stars=con('轩辕'),xiu=[],poly=None,kind='asterism')
    if re.search('积尸|质|锧|鬼中|天尸',t): return dict(stars=JISHI+(GUI if '东南' in t or '西北' in t else []),xiu=[],poly=None,kind='star')
    if '附耳' in t: return dict(stars=ONE['附耳'],xiu=[],poly=None,kind='star')
    if re.search('^西建|^建|斗建|建星',t): return dict(stars=con('建'),xiu=[],poly=None,kind='asterism')
    if re.search('井钺|钺',t): return dict(stars=con('钺')+[29655],xiu=[],poly=None,kind='star')
    if re.search('神宫',t): return dict(stars=con('神宫'),xiu=[],poly=None,kind='star')
    for a,b in ALIAS:
        if re.search(a,t):
            if a.startswith('明堂') and '心' in t: break
            if b[0]=='=': 
                st=ONE.get(b[1:]) or con(b[1:]); return dict(stars=st,xiu=[],poly=None,kind='star') if st else None
            st=[]
            for x in b.split('+'):
                if x=='天田2': continue
                if x=='五诸侯': st+=[33018,34693,36046,36962,38538]; continue
                if x=='天田': st+=con('天田')+[h for k in CONS if k.startswith('天田') for h in CONS[k]]; continue
                if x=='从官': st+=[h for k in CONS if k.startswith('从官') for h in CONS[k]]; continue
                if x=='三公': st+=[h for k in CONS if k.startswith('三公 (太微') for h in CONS[k]]; continue
                if x=='积水': st+=[35710];continue
                if x=='罚': st+=con('罚')+[80343];continue   # 变更 3c
                if x=='紫微': st+=con('紫微右垣')+con('紫微左垣');continue
                st+=con(x)
            st=[h for h in st if h in HYG]
            return dict(stars=sorted(set(st)),xiu=[],poly=None,kind='asterism') if st else None
    # 宿
    for a,b in XA.items(): t=t.replace(a,b)
    if '心' in t and '房' not in t:
        if re.search('大星|中星|中央|明堂|火',t): return dict(stars=[80763],xiu=[],poly=None,kind='star')
        if re.search('前星|太子|前$',t): return dict(stars=[80112],xiu=[],poly=None,kind='star')
        if re.search('后星|庶子',t): return dict(stars=[81266],xiu=[],poly=None,kind='star')
    if '毕' in t and re.search('大星|赤星',t): return dict(stars=[ALDE],xiu=[],poly=None,kind='star')
    if t[0]=='左' and '角' in t: return dict(stars=[65474],xiu=[],poly=None,kind='star')
    if t[0]=='右' and '角' in t: return dict(stars=[66249],xiu=[],poly=None,kind='star')
    core=re.sub('(东|西|南|北|中|上|下|左|右|前|后|大|小|头|端|第|[一二两三四五六七八九]|星|距|度|口|魁|杓|柄|辕|股|骖|服|角(?=星)|之间|间|宿|等|分|旷|内|外|相|将|次|散|足|门|扇|天|边|旁|蕃|籓|明堂|元|,|、|与)','',t) if t not in XIU else t
    if t.startswith('星') and core=='' : core='星'
    if '角' in t and '角' not in core and not re.search('[氐毕井]',t): core+='角'
    xs=[x for x in core if x in XIU]
    if not xs:
        xs=[x for x in t if x in XIU and x not in('星','女','角')]
    if not xs or len(xs)>3: return None
    st=[]
    for x in xs:
        st+= (GUI+JISHI if x=='鬼' else con(x+'宿'))
        if x=='毕': st+=[21683]
        if x=='房': st+=con('钩钤')
    whole=(t in XIU) or len(xs)>1 or re.sub('宿|度|中|分','',t) in XIU
    return dict(stars=sorted(set(h for h in st if h in HYG)),xiu=xs if whole else [],poly=None,kind='asterism')
if __name__=='__main__':
    import collections,sys
    R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'work/records_raw.csv')))
    c=collections.Counter(r['target'] for r in R if r['type']=='PS'); bad=[]
    for k,v in c.most_common():
        z=resolve(k)
        if z is None or not(z['stars'] or z['poly']): bad.append((k,v))
        elif '-v' in sys.argv: print(k,v,z['kind'],z['xiu'],z['poly'],[HYG[h][5].strip() for h in z['stars'] if h in HYG][:8])
    print('未识别',len(bad),sum(b[1] for b in bad),bad[:60])
