import os
import gc
from _json import make_scanner


class Ctx:
    strict = True
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None


def tarjan(N, adj, starts):
    # Pearce-style SCC search, one array r (0 = unseen).  adj[-u] lists the
    # successors of literal u (see solve).  Finished components get ids that
    # count down from c; the mirror of every finished component is skipped
    # (BIG), because the implication graph is skew-symmetric and a conflict can
    # only sit inside one component.  Returns False when x and NOT x meet.
    r = [0] * (2 * N + 1)
    idx = 1
    c = 1 << 40
    BIG = 1 << 41
    st = []
    for s in starts:
        if r[s]:
            continue
        nb = adj[-s]
        if not nb or not adj[s]:
            continue
        u = s
        it = iter(nb)
        r[u] = iu = ru = idx
        idx += 1
        fr = []
        while True:
            for w in it:
                rw = r[w]
                if not rw:
                    nb = adj[-w]
                    if not nb:
                        r[w] = c
                        continue
                    fr.append((u, it, iu, ru))
                    u = w
                    it = iter(nb)
                    r[u] = iu = ru = idx
                    idx += 1
                    break
                if rw < ru:
                    ru = rw
            else:
                if ru == iu:
                    idx -= 1
                    if st and iu <= r[st[-1]]:
                        r[u] = c
                        mem = [u]
                        while st and iu <= r[st[-1]]:
                            w = st.pop()
                            r[w] = c
                            mem.append(w)
                            idx -= 1
                        for w in mem:
                            rn = r[-w]
                            if not rn:
                                r[-w] = BIG
                            elif rn == c:
                                return False
                    else:
                        r[u] = c
                        if not r[-u]:
                            r[-u] = BIG
                    c -= 1
                    if not fr:
                        break
                    u, it, iu, ru = fr.pop()
                else:
                    r[u] = rc = ru
                    st.append(u)
                    if not fr:
                        break
                    u, it, iu, ru = fr.pop()
                    if rc < ru:
                        ru = rc
    return True


def solve(N, v, p, M):
    # Clause (a or b) gives edges NOT a -> b and NOT b -> a.  adj is keyed so
    # that adj[a] holds the successors of NOT a; with a list the negative
    # indices give the 2N+1 slots, with a dict only used literals exist.
    q = p + 2 * M
    ev = v[p:q:2]
    od = v[p + 1:q:2]
    ap = list.append
    if M * 3 < N * 2:
        S = set(ev)
        S.update(od)
        S.update([-x for x in S])
        adj = {x: [] for x in S}
        starts = S
    else:
        adj = [[] for _ in range(2 * N + 1)]
        starts = range(-N, N + 1)
    g = adj.__getitem__
    any(map(ap, map(g, ev), od))
    any(map(ap, map(g, od), ev))
    return tarjan(N, adj, starts)


def main():
    gc.disable()
    sc = make_scanner(Ctx())
    tab = bytes.maketrans(b' \n', b',,')
    for name in os.listdir('/input'):
        with open('/input/' + name, 'rb') as f:
            data = f.read()
        try:
            v = sc('[' + data.translate(tab).decode() + '0]', 0)[0]
        except Exception:
            v = list(map(int, data.split()))
        p = 1
        out = []
        for _ in range(v[0]):
            N = v[p]
            M = v[p + 1]
            p += 2
            out.append('SAT' if solve(N, v, p, M) else 'UNSAT')
            p += 2 * M
        out.append('')
        with open('/output/' + name[:-3] + '.out', 'w') as f:
            f.write('\n'.join(out))


main()
os._exit(0)
