import sympy as sp, sys, itertools, networkx as nx
x=sp.symbols('x')
def dks(G):
    n=G.number_of_nodes(); nodes=list(G)
    dist=dict(nx.all_pairs_shortest_path_length(G))
    D=sp.Matrix(n,n,lambda i,j: dist[nodes[i]][nodes[j]])
    cp=D.charpoly(x)   # det(xI - D)
    c=cp.all_coeffs()[::-1]  # c[k] coeff of x^k in det(xI-D) ; det(D-xI)=(-1)^n det(xI-D)
    d=[]
    for k in range(n-1):
        dk=sp.Rational(abs(c[k])*2**k, 2**(n-2)); assert dk.q==1; d.append(int(dk))
    return d
if __name__=='__main__':
    for n in range(2,15):
        print('P',n,dks(nx.path_graph(n)))
