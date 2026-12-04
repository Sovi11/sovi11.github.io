import sympy as sp
from formulas import star_d
from math import comb
n,k=sp.symbols('n k',positive=True)
g=lambda kk: n-1+3*kk-4*kk/(n-kk)
# closed form check
for N in range(3,40):
    assert [comb(N-1,K)*sp.Rational(N-1+3*K)-sp.Rational(4*K,N-K)*comb(N-1,K) for K in range(N-1)]==star_d(N)
print("star closed form d_k = C(n-1,k)(n-1+3k-4k/(n-k)) verified n<40")
# ratio d_{k+1}/d_k - 1 numerator
R=(n-1-k)/(k+1)*g(k+1)/g(k)
num=sp.factor(sp.numer(sp.together(R-1)))
den=sp.factor(sp.denom(sp.together(R-1)))
print("num(R-1) =",num); print("den =",den)
for par,(kk) in [("even n=2t: k=t-1 (want >0) and k=t (want <0)",None)]: pass
t=sp.symbols('t',positive=True,integer=True)
for name,nn,kk,want in [("n=2t,k=t-1",2*t,t-1,">0"),("n=2t,k=t",2*t,t,"<0"),("n=2t+1,k=t-1",2*t+1,t-1,">0"),("n=2t+1,k=t",2*t+1,t,"<0")]:
    e=sp.expand(num.subs({n:nn,k:kk})); print(name,want,":",sp.factor(e))
