import os
import gc
from _operator import neg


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
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb') as f:
        v = list(map(int, f.read().split()))
    out = []
    p = 1
    for _ in range(v[0]):
        n = v[p]
        m = v[p + 1]
        p += 2
        q = p + 2 * m
        A = v[p:q:2]
        B = v[p + 1:q:2]
        p = q
        if 2 * n > 12 * m:
            # sparse: relabel the variables that occur
            vs = set(map(abs, A))
            vs.update(map(abs, B))
            u = list(vs)
            k = len(u)
            dm = dict(zip(u, range(1, k + 1)))
            dm.update(zip(map(neg, u), range(-1, -k - 1, -1)))
            g = dm.__getitem__
            A = list(map(g, A))
            B = list(map(g, B))
            n = k
        # occ[l]: partners of clauses holding l; setting l false forces them
        occ = [[] for _ in range(2 * n + 1)]
        for a, b in zip(A, B):
            occ[a].append(b)
            occ[b].append(a)
        st = [0] * (2 * n + 1)  # 1: true, 2: false, 0: free
        sat = True
        waste = 0
        limit = 6 * m + 4 * n + 64
        for x in [x for x in range(1, n + 1) if occ[x] and occ[-x]]:
            if st[x]:
                continue
            l = x if len(occ[-x]) <= len(occ[x]) else -x
            for l in (l, -l):
                st[l] = 1
                st[-l] = 2
                seen = [l]
                stack = [l]
                ok = True
                while stack:
                    for w in occ[-stack.pop()]:
                        s = st[w]
                        if not s:
                            st[w] = 1
                            st[-w] = 2
                            stack.append(w)
                            seen.append(w)
                        elif s == 2:
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    break
                for w in seen:
                    st[w] = 0
                    st[-w] = 0
                waste += len(seen)
            else:
                sat = False
                break
            if waste > limit:
                sat = not tarjan_unsat(n, _adj(n, occ))
                break
        out.append('SAT' if sat else 'UNSAT')
    with open('/output/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(out) + '\n')
        f.flush()
    os._exit(0)


def _adj(n, occ):
    # adj[l] = occ[-l] with the same negative-index convention
    return [occ[-i] for i in range(n + 1)] + [occ[-i] for i in range(-n, 0)]


main()
