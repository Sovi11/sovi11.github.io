"""Closed forms for d_k via d_k(T) = |(n-1) sigma_k - beta_{k-1}| (Graham-Lovasz inverse + matrix-forest theorem)."""
from math import comb, isqrt
from fractions import Fraction
import math

def path_d(n):
    # d_k(P_n) = n(m-1)/m * C(n+m-1, 2m-1), m = n-k, k = 0..n-2
    out=[]
    for k in range(n-1):
        m=n-k; v=Fraction(n*(m-1),m)*comb(n+m-1,2*m-1); assert v.denominator==1; out.append(int(v))
    return out

def double_star_d(a,b):
    n=a+b+2
    sig=[0]*(n+1); beta=[0]*(n+1)
    for i in range(a+1):
        for j in range(b+1):
            mult=comb(a,i)*comb(b,j)
            # uv in S
            e=i+j+1; s=i+j+2; out=(a-i)+(b-j)
            sig[e]+=mult*s; beta[e]+=mult*((2-out)**2+out*s)
            # uv not in S
            e=i+j; U=i+1; V=j+1; eu=a-i+1; ev=b-j+1; leaves=(a-i)+(b-j)
            sig[e]+=mult*U*V; beta[e]+=mult*((2-eu)**2*V+(2-ev)**2*U+leaves*U*V)
    return [abs((n-1)*sig[k]-(beta[k-1] if k else 0)) for k in range(n-1)]

def star_d(n):  # K_{1,n-1}
    a=n-1; sig=[0]*(n+1); beta=[0]*(n+1)
    for j in range(a+1):
        mult=comb(a,j); sig[j]+=mult*(j+1); beta[j]+=mult*((2-(a-j))**2+(a-j)*(j+1))
    return [abs((n-1)*sig[k]-(beta[k-1] if k else 0)) for k in range(n-1)]

def peak(d): return max(range(len(d)), key=lambda k:d[k])
def L(n): return n//2
def U(n): return math.ceil(n-n/math.sqrt(5)) if n<10**6 else None
def path_peak_formula(n):
    # n - ceil((sqrt(5n^2+26)-1)/5), with exact integer ceil: least m>=2 with 5m^2+2m-5 >= n^2
    m=2
    while 5*m*m+2*m-5 < n*n: m+=1
    return n-m
