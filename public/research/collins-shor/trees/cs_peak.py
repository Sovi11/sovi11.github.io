"""Collins–Shor peak conjecture (Aalipour et al., arXiv:1507.02341, Conj. 1.2; Wagner arXiv:2104.14516, Conj. 2.7).

For a tree T on n vertices with distance matrix D, let delta_k be the coefficient of x^k in det(D - xI) and
d_k = 2^k |delta_k| / 2^(n-2), k = 0..n-2.  The d_k are unimodal (proved).  Conjecture: the peak index p satisfies
    L = floor(n/2) <= p <= U = ceil(n - n/sqrt(5)).
By unimodality:  p >= L  <=>  d_L > d_{L-1}     and     p <= U  <=>  d_U > d_{U+1}  (ties flagged separately).
So per tree we only need two log-ratios:
    lo = log d_L - log d_{L-1}   (must be > 0)      hi = log d_U - log d_{U+1}   (must be > 0; vacuous if U = n-2)
We record, per n, the minimum of lo and hi over all trees, the trees attaining them, and every tree with
lo or hi < TOL, which is then re-checked in exact integer arithmetic (sympy charpoly).

Numerics: D of a tree has exactly one positive eigenvalue lam1 (Graham–Lovász); with mu_i = -lam_i > 0 the
polynomial prod(x + mu_i) has positive coefficients, and coef_k(det(xI-D)) = p_{k-1} - lam1 p_k: one subtraction
per coefficient, so any tree whose margin is near rounding error is flagged and re-checked exactly.

    python cs_peak.py n            (writes cs_peak_n.json)
"""
import importlib, json, math, sys, time
import numpy as np

_tr = importlib.import_module('networkx.generators.nonisomorphic_trees')
TOL = 1e-6


def level_sequences(n):
    """All free trees on n >= 2 vertices as level sequences (WROM, as in networkx.nonisomorphic_trees)."""
    if n == 2:
        yield [0, 1]
        return
    layout = list(range(n // 2 + 1)) + list(range(1, (n + 1) // 2))
    while layout is not None:
        layout = _tr._next_tree(layout)
        if layout is not None:
            yield layout
            layout = _tr._next_rooted_tree(layout)


def parents(lev):
    par = [0] * len(lev)
    last = {}
    for i, d in enumerate(lev):
        if i:
            par[i] = last[d - 1]
        last[d] = i
    return par


def batch_margins(levs, n, L, U):
    B = len(levs)
    lev = np.array(levs, dtype=np.int64)
    par = np.array([parents(l) for l in levs], dtype=np.int64)
    anc = np.zeros((B, n, n), dtype=np.float64)
    ar = np.arange(B)
    anc[:, 0, 0] = 1
    for i in range(1, n):
        anc[:, i, :] = anc[ar, par[:, i], :]
        anc[:, i, i] = 1
    C = anc @ anc.transpose(0, 2, 1)                     # common ancestors = depth(lca) + 1
    dep = lev.astype(np.float64)
    D = dep[:, :, None] + dep[:, None, :] - 2 * (C - 1)
    lam = np.linalg.eigvalsh(D)                          # ascending; lam[:, -1] > 0, rest < 0
    lam1 = lam[:, -1]
    mu = -lam[:, :-1]                                    # (B, n-1), positive
    # p[m] = coefficient of x^m in prod(x + mu_i): build by repeated multiplication (positive terms only)
    p = np.zeros((B, n), dtype=np.float64)
    p[:, 0] = 1.0
    for i in range(n - 1):
        p[:, 1:] = p[:, 1:] * mu[:, i:i + 1] + p[:, :-1]
        p[:, 0] = p[:, 0] * mu[:, i]
    # p now holds coefficients of degree 0..n-1 of prod (x + mu_i) (degree n-1 leading coefficient = 1)

    def logd(k):   # log d_k up to the common constant -(n-2) log 2
        prev = p[:, k - 1] if k >= 1 else 0.0
        c = lam1 * p[:, k] - prev                        # = -coef_k(det(xI - D)) > 0 for k <= n-2
        return k * math.log(2) + np.log(c)

    lo = logd(L) - logd(L - 1)
    hi = logd(U) - logd(U + 1) if U + 1 <= n - 2 else np.full(B, np.inf)
    return lo, hi, (lam[:, :-1] < 0).all(axis=1) & (lam1 > 0)


def charpoly_int(A):
    """Exact det(xI - A) for an integer matrix, Faddeev–LeVerrier; returns coefficients low -> high.
    Every division is checked to be exact (true for integer A)."""
    n = len(A)
    c = [0] * (n + 1)
    c[n] = 1
    M = [[0] * n for _ in range(n)]
    for k in range(1, n + 1):
        # M_k = A M_{k-1} + c_{n-k+1} I
        AM = [[sum(A[i][t] * M[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        for i in range(n):
            AM[i][i] += c[n - k + 1]
        M = AM
        tr = sum(sum(A[i][t] * M[t][i] for t in range(n)) for i in range(n))
        assert tr % k == 0
        c[n - k] = -tr // k
    return c


def exact_d(lev):
    from fractions import Fraction
    n = len(lev)
    par = parents(lev)
    adj = [[] for _ in range(n)]
    for i in range(1, n):
        adj[i].append(par[i]); adj[par[i]].append(i)
    D = [[0] * n for _ in range(n)]
    for s in range(n):
        dist = {s: 0}; q = [s]
        for u in q:
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1; q.append(v)
        for t in range(n):
            D[s][t] = dist[t]
    cp = charpoly_int(D)                                 # det(xI - D) coefficients, low to high
    return [Fraction(2 ** k * abs(cp[k]), 2 ** (n - 2)) for k in range(n - 1)]


def run(n, batch=20000):
    L = n // 2
    U = math.ceil(n - n / math.sqrt(5))
    t0 = time.time()
    cnt = 0
    best_lo = (math.inf, None); best_hi = (math.inf, None)
    flagged = []
    sign_fail = 0
    buf = []

    def flush():
        nonlocal best_lo, best_hi, sign_fail
        lo, hi, ok = batch_margins(buf, n, L, U)
        sign_fail += int((~ok).sum())
        i = int(np.argmin(lo))
        if lo[i] < best_lo[0]:
            best_lo = (float(lo[i]), list(buf[i]))
        j = int(np.argmin(hi))
        if hi[j] < best_hi[0]:
            best_hi = (float(hi[j]), list(buf[j]))
        for k in np.nonzero((lo < TOL) | (hi < TOL))[0]:
            flagged.append(list(buf[k]))

    for lev in level_sequences(n):
        buf.append(lev)
        cnt += 1
        if len(buf) == batch:
            flush(); buf.clear()
    if buf:
        flush()
    exact = []
    for lev in flagged[:200]:
        d = exact_d(lev)
        pk = max(range(len(d)), key=lambda k: d[k])
        exact.append({'lev': lev, 'peak': pk, 'ok': L <= pk <= U})
    out = {'n': n, 'trees': cnt, 'L': L, 'U': U, 'min_lo': best_lo[0], 'min_lo_tree': best_lo[1],
           'min_hi': best_hi[0], 'min_hi_tree': best_hi[1], 'n_flagged': len(flagged), 'exact_rechecks': exact,
           'spectrum_sign_failures': sign_fail, 'violations_float': None, 'sec': round(time.time() - t0, 1)}
    out['verdict'] = ('HOLDS' if best_lo[0] > TOL and best_hi[0] > TOL and sign_fail == 0
                      else 'CHECK FLAGGED (see exact_rechecks)')
    json.dump(out, open(f'cs_peak_{n}.json', 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('n', 'trees', 'L', 'U', 'min_lo', 'min_hi', 'n_flagged', 'spectrum_sign_failures', 'verdict', 'sec')}), flush=True)
    return out


if __name__ == '__main__':
    for n in map(int, sys.argv[1:]):
        run(n)
