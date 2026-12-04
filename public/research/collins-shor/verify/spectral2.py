import networkx as nx, numpy as np, sys, json
from spectral import dk_float
out={}
for n in range(int(sys.argv[1]),int(sys.argv[2])+1):
    lo,hi=9,-9; Mmin=(9e9,None); Mmax=(-1,None); cnt=0
    for T in nx.nonisomorphic_trees(n):
        d=dk_float(T); p=int(np.argmax(d))
        A=nx.to_numpy_array(T); th=np.linalg.eigvalsh(np.diag(A.sum(1))-A); M=n-np.sum(1/(1+th))
        lo=min(lo,p-M); hi=max(hi,p-M); cnt+=1
        if M<Mmin[0]: Mmin=(M,sorted(d for _,d in T.degree()))
        if M>Mmax[0]: Mmax=(M,sorted(d for _,d in T.degree()))
    out[n]=dict(trees=cnt,p_minus_M=[lo,hi],M_min=Mmin[0],M_min_degs=Mmin[1],M_max=Mmax[0],M_max_degs=Mmax[1])
    print(n,out[n],flush=True)
json.dump(out,open('spectral_%s_%s.json'%(sys.argv[1],sys.argv[2]),'w'))
