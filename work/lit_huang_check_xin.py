import swisseph as swe, math
def precess(ra,de,T): # J2000 -> date, IAU1976, T centuries
    s=math.pi/180/3600
    z1=(2306.2181*T+0.30188*T*T+0.017998*T**3)*s; z=(2306.2181*T+1.09468*T*T+0.018203*T**3)*s; th=(2004.3109*T-0.42665*T*T-0.041833*T**3)*s
    r,d=math.radians(ra),math.radians(de)
    A=math.cos(d)*math.sin(r+z1);B=math.cos(th)*math.cos(d)*math.cos(r+z1)-math.sin(th)*math.sin(d)
    return math.degrees(math.atan2(A,B)+z)%360
S={'fang':(239.712972,-26.114108,-12,-26.),'xin':(245.297149,-25.592792,-10.6,-16.3),'wei':(252.967629,-38.047380,-10.6,-22.)}
def ra(k,T):
    a,d,p,q=S[k]; Y=T*100; return precess(a+p*Y/3.6e6/math.cos(math.radians(d)),d+q*Y/3.6e6,T)
E1=swe.FLG_MOSEPH|swe.FLG_SPEED|swe.FLG_NONUT; Q=E1|swe.FLG_EQUATORIAL
for T in(-25,-20,-10,0): print(T,'xin width RA',round(ra('wei',T)-ra('xin',T),2),'fang',round(ra('xin',T)-ra('fang',T),2))
j=swe.julday(-519,1,1,0,swe.JUL_CAL); j1=swe.julday(1900,12,31,0); prev=None; ex=[];ap=[];ns=[]
while j<j1:
    v=swe.calc(j,swe.MARS,E1)[0][3]
    if prev is not None and prev*v<0:
        T=(j-2451545)/36525; L=swe.calc(j,swe.MARS,Q)[0][0]; a,b,c=ra('fang',T),ra('xin',T),ra('wei',T)
        y=swe.revjul(j,swe.JUL_CAL if j<2299161 else swe.GREG_CAL)[:3]; k='留逆' if v<0 else '留顺'
        t='%d-%d-%d%s'%(*y,k)
        if b<=L<=c: ex.append(t)
        elif a+3<=L<=c+3: ap.append(t)
    prev=v; j+=1
print(len(ex),ex); print(len(ap),ap)
