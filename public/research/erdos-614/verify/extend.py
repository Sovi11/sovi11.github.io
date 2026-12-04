import ex614, json, time, sys
r=json.load(open('ex614.json'))
for n in range(14,int(sys.argv[1])+1):
    t=r[str(n-1)]['ex']+1; best=None; t0=time.time()
    while True:
        el=ex614.solve(n,t+1)
        if el is None: break
        assert ex614.check(n,el); t=len(el); best=el
    if best is None: best=ex614.solve(n,t)
    r[str(n)]=dict(ex=t,f=n*(n-1)//2-t,witness=best,sec=round(time.time()-t0,1)); json.dump(r,open('ex614.json','w'))
    print(n,'ex=',t,'f(n,3)=',n*(n-1)//2-t,'%.1fs'%(time.time()-t0),flush=True)
