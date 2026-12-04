import networkx as nx, math
from exact import dks
from formulas import *
# 1) formulas vs exact determinants
for n in range(3,15):
    assert path_d(n)==dks(nx.path_graph(n)), n
    assert star_d(n)==dks(nx.star_graph(n-1)), n
for a in range(1,7):
    for b in range(a,7):
        G=nx.Graph([(0,1)]+[(0,2+i) for i in range(a)]+[(1,2+a+j) for j in range(b)])
        assert double_star_d(a,b)==dks(G),(a,b)
print("formulas match exact determinants (paths/stars n<=14, double stars a,b<=6)")
# 2) path peak formula, and where it hits U
hitsU=[]; 
for n in range(3,2001):
    d=path_d(n); p=peak(d); assert sorted(d)[-1]!=sorted(d)[-2] or n<4
    assert p==path_peak_formula(n),n
    u=math.ceil(n-n/math.sqrt(5)); fl=math.floor(n-n/math.sqrt(5))
    assert p in (u,fl),(n,p,u)
    if p==u: hitsU.append(n)
print("path peak formula exact for 3<=n<=2000; peak in {floor,ceil}(n-n/sqrt5) always")
print("path attains U for", len([x for x in hitsU if x<=400]), "n<=400; first ones:", hitsU[:15])
# 3) stars and double stars: peak vs L, and lower margin d_L/d_{L-1}-1
for n in [10,20,26,50,100,200,400]:
    ds=star_d(n); a=(n-2)//2; b=n-2-a; dd=double_star_d(a,b)
    Ln=n//2
    print(n,"star peak",peak(ds),"L",Ln,"star margin %.5f"%(ds[Ln]/ds[Ln-1]-1),
          "| dstar(%d,%d) peak"%(a,b),peak(dd),"margin %.5f"%(dd[Ln]/dd[Ln-1]-1),"n*margin %.3f"%(n*(dd[Ln]/dd[Ln-1]-1)))
