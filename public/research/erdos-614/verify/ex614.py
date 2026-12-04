"""ex(n, {C5, K_{2,3}, K1 v 2K2}) = max edges of an n-vertex graph with no 5 vertices spanning a subgraph of min degree >= 2.
Erdős #614 (k=3): f(n,3) = C(n,2) - ex(n, F) (Tang–Ma, forum 7 Jan 2026).
SAT (CaDiCaL via pysat) + Codish et al. lex symmetry breaking on adjacent rows; witnesses re-checked by brute force."""
import itertools, sys, time, json
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

def build(n, sb=True):
    pool=IDPool(); E=lambda i,j: pool.id(('e',min(i,j),max(i,j)))
    cl=[]
    V=range(n)
    for S in itertools.combinations(V,5):          # C5
        a=S[0]
        for p in itertools.permutations(S[1:]):
            if p[0]<p[3]:
                cyc=(a,)+p; cl.append([-E(cyc[t],cyc[(t+1)%5]) for t in range(5)])
    for a,b in itertools.combinations(V,2):        # K_{2,3}
        rest=[x for x in V if x not in (a,b)]
        for T in itertools.combinations(rest,3):
            cl.append([-E(a,x) for x in T]+[-E(b,x) for x in T])
    for v in V:                                    # K1 v 2K2 (bowtie)
        rest=[x for x in V if x!=v]
        for Q in itertools.combinations(rest,4):
            a,b,c,d=Q
            for (p,q),(r,s) in [((a,b),(c,d)),((a,c),(b,d)),((a,d),(b,c))]:
                cl.append([-E(v,p),-E(v,q),-E(p,q),-E(v,r),-E(v,s),-E(r,s)])
    if sb:   # row i >=_lex row i+1 on columns outside {i,i+1}  (Codish, Miller, Prosser, Stuckey 2019: sound for graph search)
        for i in range(n-1):
            cols=[j for j in V if j not in (i,i+1)]
            if not cols: continue
            # eq_k: rows equal on first k cols; enforce: eq_k -> (x_k >= y_k) and eq_{k+1} <-> eq_k & (x_k == y_k)
            prev=None
            for k,j in enumerate(cols):
                x,y=E(i,j),E(i+1,j)
                if prev is None: cl.append([x,-y])
                else: cl.append([-prev,x,-y])
                eq=pool.id(('eq',i,k))
                # eq -> prev ; eq -> (x<->y) ; (prev & x==y) -> eq
                if prev is not None: cl.append([-eq,prev])
                cl += [[-eq,-x,y],[-eq,x,-y]]
                cl.append(([-prev] if prev is not None else [])+[eq,-x,-y]); cl.append(([-prev] if prev is not None else [])+[eq,x,y])
                prev=eq
    edges=[E(i,j) for i,j in itertools.combinations(V,2)]
    return pool, cl, edges

def check(n, edge_list):
    adj=[set() for _ in range(n)]
    for i,j in edge_list: adj[i].add(j); adj[j].add(i)
    for S in itertools.combinations(range(n),5):
        if all(len(adj[v] & set(S))>=2 for v in S): return False
    return True

def solve(n, t, sb=True):
    pool,cl,edges=build(n,sb)
    if t>len(edges): return None
    if t<=0: t=1
    card=CardEnc.atleast(lits=edges,bound=t,vpool=pool,encoding=EncType.seqcounter)
    with Cadical153(bootstrap_with=cl+card.clauses) as s:
        if s.solve():
            m=set(l for l in s.get_model() if l>0)
            el=[(i,j) for i,j in itertools.combinations(range(n),2) if pool.id(('e',i,j)) in m]
            return el
        return None

if __name__=='__main__':
    N=int(sys.argv[1]); res={}
    lb=0
    for n in range(1,N+1):
        t=max(lb,0); best=None; t0=time.time()
        while True:
            el=solve(n,t+1) if n>=2 else None
            if el is None: break
            assert check(n,el); t=len(el); best=el
        if best is None and n>=2:
            best=solve(n,t) 
        res[n]=dict(ex=t, f=n*(n-1)//2-t, witness=best, sec=round(time.time()-t0,2))
        print(n,"ex=",t,"f(n,3)=",n*(n-1)//2-t,"(%.1fs)"%(time.time()-t0),flush=True)
        lb=t+1   # pendant vertex keeps the family-free property
        json.dump(res,open('ex614.json','w'))
