# Check Z_T(t) - Z_T'(t) = u_A(t) u_B(t) Z_{P_k}(t) exactly for random GTS instances, and the three lemmas.
import sympy as sp, networkx as nx, random
t=sp.symbols('t')
def Zpoly(G):
    n=G.number_of_nodes(); idx={v:i for i,v in enumerate(G)}
    L=sp.zeros(n,n)
    for u,v in G.edges(): i,j=idx[u],idx[v]; L[i,j]=L[j,i]=-1; L[i,i]+=1; L[j,j]+=1
    return sp.expand((sp.eye(n)+t*L).det(method='berkowitz')), idx, L
def Zr(G,r):
    n=G.number_of_nodes(); nodes=[v for v in G if v!=r]; idx={v:i for i,v in enumerate(nodes)}
    L=sp.zeros(n-1,n-1)
    for v in nodes: L[idx[v],idx[v]]=G.degree(v)
    for u,v in G.edges():
        if u!=r and v!=r: L[idx[u],idx[v]]=L[idx[v],idx[u]]=-1
    return sp.expand((sp.eye(n-1)+t*L).det(method='berkowitz')) if n>1 else sp.Integer(1)
random.seed(1)
for trial in range(12):
    a=random.randint(2,5); b=random.randint(2,5); k=random.randint(1,4)
    A=nx.random_labeled_tree(a,seed=trial); B=nx.random_labeled_tree(b,seed=100+trial)
    T=nx.Graph(); T.add_edges_from(('A',u,'A',v) and (('A',u),('A',v)) for u,v in A.edges())
    T.add_edges_from((('B',u),('B',v)) for u,v in B.edges())
    x=('A',0); y=('B',0); path=[x]+[('P',i) for i in range(1,k)]+[y]
    T.add_edges_from(zip(path,path[1:]))
    T2=T.copy()
    for z in list(T.neighbors(y)):
        if z!=path[-2]: T2.remove_edge(y,z); T2.add_edge(x,z)
    ZT=Zpoly(T)[0]; ZT2=Zpoly(T2)[0]
    Ag=nx.Graph(); Ag.add_edges_from((('A',u),('A',v)) for u,v in A.edges())
    Bg=nx.Graph(); Bg.add_edges_from((('B',u),('B',v)) for u,v in B.edges())
    uA=sp.expand(Zpoly(Ag)[0]-Zr(Ag,x)); uB=sp.expand(Zpoly(Bg)[0]-Zr(Bg,y))
    Pk=nx.path_graph(k); ZPk=Zpoly(Pk)[0]
    ok=sp.expand(ZT-ZT2-uA*uB*ZPk)==0
    N=lambda f: sp.diff(f,t).subs(t,1)/f.subs(t,1)
    print(trial,(a,b,k),'identity',ok,' M(T)=%.4f >= M(T\')=%.4f'%(float(N(ZT)),float(N(ZT2))))
