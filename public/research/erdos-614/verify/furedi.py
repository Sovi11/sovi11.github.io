"""Lower bound for ex(n,{C5,K23,bowtie}): bipartite double cover of Füredi's K_{2,3}-free graph (t=2, H={±1}).
n = q^2-1 vertices, q(q^2-1)/2 edges. Verified F-free by brute force over all 5-sets for small q."""
import itertools, sys, math
from ex614 import check
def furedi_cover(q):          # q odd prime
    F=range(q); cls={}; reps=[]
    for a in F:
        for b in F:
            if (a,b)==(0,0): continue
            key=min((a,b),((-a)%q,(-b)%q))
            if key not in cls: cls[key]=len(reps); reps.append(key)
    N=len(reps); edges=[]
    for i,(a,b) in enumerate(reps):
        for j,(c,d) in enumerate(reps):
            if (a*c+b*d)%q in (1,q-1): edges.append((i,N+j))   # (x,0)-(y,1), loops included
    return 2*N, edges
for q in [3,5,7]:
    n,el=furedi_cover(q)
    # codegree check (fast) then full brute-force F-freeness
    adj=[set() for _ in range(n)]
    for i,j in el: adj[i].add(j); adj[j].add(i)
    maxco=max(len(adj[x]&adj[y]) for x,y in itertools.combinations(range(n),2))
    ok=check(n,el) if n<=48 else None
    print(f"q={q}: n={n} edges={len(el)} (= q(q^2-1)/2 = {q*(q*q-1)//2}), n^1.5/2={n**1.5/2:.1f}, max codegree={maxco}, F-free(brute force)={ok}")
