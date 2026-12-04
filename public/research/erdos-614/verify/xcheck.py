from ex614 import solve
import json, time
r=json.load(open('ex614.json'))
for n in range(5,11):
    ex=r[str(n)]['ex']; t0=time.time()
    a=solve(n,ex,sb=False); b=solve(n,ex+1,sb=False)
    print(n,"no symmetry breaking: ex achievable",a is not None,"| ex+1 impossible",b is None,"%.1fs"%(time.time()-t0),flush=True)
