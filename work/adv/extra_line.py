import cluster_test as C
def line(nm,ev,k,lo,hi,**kw):
    X,y,h,use=C.prep(ev,k,lo,hi,**kw)
    b=C.block(X,y,h,use,1000); r=C.robust(X,y,h,use); q=C.exact(y,h,use); o,e,p,sd=C.hyper(y,h,use,5000)
    print(f"{nm}: 没发生 {int((y*h).sum())}/{y.sum()} 吻合 {int(((1-y)*h).sum())}/{(1-y).sum()} | RR{float(q['RR']):.2f} CI{float(q['RR95'][0]):.2f}-{float(q['RR95'][1]):.2f} | p层内{p:.3f} p整行{b[2]:.3f} p簇{r[3]:.3f}")
