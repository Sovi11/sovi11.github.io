import networkx as nx, numpy as np, math, sys
from collections import Counter
def dk_float(G):
    n=G.number_of_nodes(); D=nx.floyd_warshall_numpy(G); lam=np.linalg.eigvalsh(D)
    lam1=lam[-1]; mu=-lam[:-1]
    # coefficients of prod(x+mu_i) via log-domain poly (positive coeffs)
    c=np.array([1.0])
    for m in mu: c=np.convolve(c,[m,1.0])     # c[k] coeff of x^k
    d=np.array([(lam1*c[k]-(c[k-1] if k else 0))*2.0**k for k in range(n-1)])
    return d
def stats(n):
    diffs=Counter(); worst=(0,None); mx=-9; mn=9
    for T in nx.nonisomorphic_trees(n):
        d=dk_float(T); p=int(np.argmax(d))
        A=nx.to_numpy_array(T); th=np.linalg.eigvalsh(np.diag(A.sum(1))-A)
        M=n-np.sum(1/(1+th))         # = sum theta/(1+theta)
        e=p-M; mx=max(mx,e); mn=min(mn,e)
        diffs[round(e)]+=1
    return mn,mx,dict(diffs)
if __name__=="__main__":
  for n in range(6,int(sys.argv[1])+1):
      print(n, "p - (n - tr(I+L)^-1) in [%.3f, %.3f]"%stats(n)[:2])
