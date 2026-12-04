import networkx as nx, numpy as np, sys, itertools
from fractions import Fraction
def lapcoef(T):
    # sigma_k = coefficient: det(xI+L) = sum_k sigma_k x^{n-k}; exact via integer Faddeev-LeVerrier-free method: use np.poly then round (n<=14 safe)
    idx={v:i for i,v in enumerate(sorted(T))}; n=len(idx); L=np.zeros((n,n))
    for u,v in T.edges(): i,j=idx[u],idx[v]; L[i,j]=L[j,i]=-1; L[i,i]+=1; L[j,j]+=1
    ev=np.linalg.eigvalsh(L)
    c=np.poly(-ev)  # coefficients of prod (x+mu)
    c=[int(round(v)) for v in c]  # c[k] = sigma_k (x^{n-k})
    return c
def M(c):
    # M = sum k sigma_k / sum sigma_k   (expected #edges of uniform rooted spanning forest)
    return Fraction(sum(k*v for k,v in enumerate(c)), sum(c))
def gts_images(T):
    # all trees obtainable by one generalized tree shift (Csikvari 2010)
    out=[]
    deg=dict(T.degree())
    nodes=list(T)
    for x in nodes:
        for y in nodes:
            if x>=y and False: pass
            if x==y: continue
            P=nx.shortest_path(T,x,y)
            if any(deg[v]!=2 for v in P[1:-1]): continue
            if deg[x]==1 or deg[y]==1: continue
            # move y's neighbours other than P[-2] to x
            T2=T.copy()
            for z in list(T.neighbors(y)):
                if z==P[-2]: continue
                T2.remove_edge(y,z); T2.add_edge(x,z)
            out.append(T2)
    return out
n=int(sys.argv[1])
bad=0; checked=0; Mbad=0
for T in nx.nonisomorphic_trees(n):
    c=lapcoef(T); mT=M(c)
    for T2 in gts_images(T):
        c2=lapcoef(T2); checked+=1
        # expect T2 closer to star: sigma_k(T2) <= sigma_k(T); MLR: c[k]/c2[k] nondecreasing in k  <=> c[k+1]*c2[k] >= c[k]*c2[k+1]
        mlr=all(c[k+1]*c2[k] >= c[k]*c2[k+1] for k in range(len(c)-1) if c[k]>0 and c2[k]>0 and c[k+1]>0)
        if not mlr: bad+=1
        if M(c2) > mT: Mbad+=1
print(n,"GTS pairs",checked,"MLR failures",bad,"M increases under GTS (should be 0):",Mbad)
