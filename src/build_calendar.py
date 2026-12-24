"""DILA/DDBC Time Authority -> data/calendar_months.csv  (每个政权每个月的朔日 JDN)"""
import re,csv,sys,json
from opencc import OpenCC
cc=OpenCC('t2s')
sql=open('external/dila/authority_time/SQL/authority_time_chinese.sql',encoding='utf-8').read()
def rows(t):
    out=[]
    for m in re.finditer(r"INSERT INTO `%s` VALUES (.*?);\n"%t,sql,re.S):
        s=m.group(1);i=0
        while i<len(s):
            if s[i]!='(':i+=1;continue
            i+=1;cur=[];tok='';q=False;isq=False
            while True:
                c=s[i]
                if q:
                    if c=='\\':tok+=s[i+1];i+=2;continue
                    if c=="'":q=False
                    else:tok+=c
                else:
                    if c=="'":q=True;isq=True
                    elif c in',)':
                        cur.append(tok if isq else (None if tok=='NULL' else int(tok)));tok='';isq=False
                        if c==')':i+=1;break
                    else:tok+=c
                i+=1
            out.append(tuple(cur))
    return out
dyn={}
for d,n,r,l in rows('t_dynasty_names'):
    if r==0: dyn[d]=cc.convert(n)
emp={};empd={}
for e,d in rows('t_emperor'): empd[e]=d
for e,n,r,l in rows('t_emperor_names'):
    if r==0: emp[e]=cc.convert(n)
era={};erae={}
for a,e in rows('t_era'): erae[a]=e
for a,n,r,l in rows('t_era_names'): era.setdefault(a,[]).append(cc.convert(n))
M=rows('t_month')
with open('data/calendar_months.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow('month_id,dynasty,emperor,era,era_alt,year,year_gz,month,month_name,leap,jd_first,jd_last,start_from,status,dila_eclipse'.split(','))
    for i,yn,mo,mn,lp,a,f1,l1,ygz,sf,st,ec in M:
        w.writerow([i,dyn.get(empd.get(erae.get(a))),emp.get(erae.get(a)),era.get(a,[''])[0],'|'.join(era.get(a,[])[1:]),yn,cc.convert(ygz),mo,cc.convert(mn),lp,f1,l1,sf,st,ec])
print(len(M))
