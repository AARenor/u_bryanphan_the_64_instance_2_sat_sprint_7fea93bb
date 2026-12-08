import os
import gc
from _collections import defaultdict
from _json import make_scanner
from _operator import neg, mul
from itertools import compress

ap = list.append


class _Ctx:
    # Minimal context for the C JSON scanner: it turns the whole input, once the
    # whitespace is commas, into one list of ints without a Python-level loop.
    strict = True
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    memo = {}


SCAN = make_scanner(_Ctx())
COMMAS = bytes.maketrans(b"\n ", b",,")
POS = (0).__lt__


def tarjan_unsat(n, adj):
    # Fallback: iterative Tarjan SCC; adj[l] = successors of literal l.
    # Returns True if some variable shares an SCC with its negation.
    size = 2 * n + 1
    idx = [0] * size
    low = idx[:]
    its = idx[:]
    cnt = 0
    cid = 1 << 30
    for r in range(-n, n + 1):
        if idx[r] or not adj[r]:
            continue
        cnt += 1
        idx[r] = low[r] = cnt
        stk = [r]
        cs = [r]
        its[r] = iter(adj[r])
        while cs:
            x = cs[-1]
            for w in its[x]:
                i = idx[w]
                if not i:
                    cnt += 1
                    idx[w] = low[w] = cnt
                    stk.append(w)
                    cs.append(w)
                    its[w] = iter(adj[w])
                    break
                if i < low[x]:
                    low[x] = i
            else:
                cs.pop()
                lx = low[x]
                if lx == idx[x]:
                    cid += 1
                    if stk[-1] == x:
                        stk.pop()
                        idx[x] = cid
                    else:
                        k = len(stk)
                        while stk[k - 1] != x:
                            k -= 1
                        k -= 1
                        mem = stk[k:]
                        del stk[k:]
                        for w in mem:
                            idx[w] = cid
                        for w in mem:
                            if idx[-w] == cid:
                                return True
                else:
                    y = cs[-1]
                    if lx < low[y]:
                        low[y] = lx
    return False


def main():
    gc.disable()
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        raw = f.read()
    # Every line ends with a newline, so the translated text ends with a comma: the
    # extra 0 closes the list and is never read.
    v = SCAN("[" + raw.translate(COMMAS).decode() + "0]", 0)[0]
    out = []
    p = 1
    for _ in range(v[0]):
        n = v[p]
        m = v[p + 1]
        p += 2
        q = p + 2 * m
        A = v[p:q:2]
        B = v[p + 1 : q : 2]
        p = q
        # occ[l]: partners of the clauses holding l; making l false forces them.
        # Only variables seen in both polarities need a trial: a literal whose
        # negation is in no clause can always be set true.
        # Dense instance: a list indexed with negative literals wrapping around.
        # Very sparse instance: a dict, to avoid allocating 2n+1 lists.
        if n > 3 * m:
            occ = defaultdict(list)
            g = occ.__getitem__
            list(map(ap, map(g, A), B))
            list(map(ap, map(g, B), A))
            S = set(A)
            S.update(B)
            xs = filter(POS, S.intersection(map(neg, S)))
        else:
            occ = [[] for _ in range(2 * n + 1)]
            g = occ.__getitem__
            list(map(ap, map(g, A), B))
            list(map(ap, map(g, B), A))
            xs = compress(range(1, n + 1), map(mul, map(len, occ[1 : n + 1]), map(len, occ[:-n - 1 : -1])))
        st = [0] * (2 * n + 1)  # 1: true, 2: false, 0: free
        sat = True
        waste = 0
        limit = 6 * m + 4 * n + 64
        for x in xs:
            if st[x]:
                continue
            # Try the polarity with fewer clauses to satisfy first.
            l = x if len(occ[-x]) <= len(occ[x]) else -x
            for l in (l, -l):
                st[l] = 1
                st[-l] = 2
                seen = [l]
                for u in seen:
                    for w in occ[-u]:
                        s = st[w]
                        if not s:
                            st[w] = 1
                            st[-w] = 2
                            seen.append(w)
                        elif s == 2:
                            break
                    else:
                        continue
                    break
                else:
                    break
                for w in seen:
                    st[w] = 0
                    st[-w] = 0
                waste += len(seen)
            else:
                sat = False
                break
            if waste > limit:
                sat = not tarjan_unsat(n, [occ[-i] for i in range(n + 1)] + [occ[-i] for i in range(-n, 0)])
                break
        out.append("SAT" if sat else "UNSAT")
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(out) + "\n")
    os._exit(0)


main()
