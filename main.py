import os, sys
sys.setrecursionlimit(10000)

def solve_one(N, grid, cons):
    # domains bitmask bit v (1..N)
    full = (1 << (N + 1)) - 2  # bits 1..N
    dom = [full] * (N * N)
    for r in range(N):
        for c in range(N):
            v = grid[r][c]
            if v:
                dom[r * N + c] = 1 << v
    less = [[] for _ in range(N * N)]   # cells greater than i
    greater = [[] for _ in range(N * N)]  # cells less than i
    for r1, c1, r2, c2 in cons:
        a = r1 * N + c1; b = r2 * N + c2
        less[a].append(b); greater[b].append(a)
    # chain bounds: longest inequality chain below/above each cell
    # (Bellman-Ford style relaxation; N*N <= 64, K small)
    lo = [1] * (N * N); hi = [N] * (N * N)
    for _ in range(N * N):
        upd = False
        for r1, c1, r2, c2 in cons:
            a = r1 * N + c1; b = r2 * N + c2
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1; upd = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1; upd = True
        if not upd:
            break
    for i in range(N * N):
        mask = ((1 << (hi[i] + 1)) - 1) & ~((1 << lo[i]) - 1) & full
        dom[i] &= mask

    rows = [[r * N + c for c in range(N)] for r in range(N)]
    cols = [[r * N + c for r in range(N)] for c in range(N)]
    units = rows + cols
    peers = [[] for _ in range(N * N)]
    for i in range(N * N):
        r, c = divmod(i, N)
        s = set(rows[r]) | set(cols[c]); s.discard(i)
        peers[i] = list(s)

    def propagate(dom):
        # returns dom or None; dom is list mutated copy owned by caller
        changed = True
        while changed:
            changed = False
            # inequality bounds: a<b => a <= max(b)-1, b >= min(a)+1
            for a in range(N * N):
                if not less[a]:
                    continue
                da = dom[a]
                if da == 0:
                    return None
                min_a = (da & -da).bit_length() - 1
                for b in less[a]:
                    db = dom[b]
                    if db == 0:
                        return None
                    max_b = db.bit_length() - 1
                    # prune a >= max_b
                    na = da & ((1 << max_b) - 1)
                    # prune b <= min_a
                    nb = db & ~((1 << (min_a + 1)) - 1) & full
                    if na == 0 or nb == 0:
                        return None
                    if na != da:
                        dom[a] = da = na; changed = True
                    if nb != db:
                        dom[b] = nb; changed = True
            # singles in row/col
            for i in range(N * N):
                d = dom[i]
                if d == 0:
                    return None
                if d & (d - 1) == 0:
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return None
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return None
                            changed = True
            # hidden singles
            for unit in units:
                for v in range(1, N + 1):
                    bit = 1 << v
                    cnt = 0; pos = -1
                    for i in unit:
                        if dom[i] & bit:
                            cnt += 1; pos = i
                            if cnt > 1:
                                break
                    if cnt == 0:
                        return None
                    if cnt == 1 and dom[pos] != bit:
                        dom[pos] = bit; changed = True
        return dom

    def search(dom):
        dom = propagate(dom)
        if dom is None:
            return None
        # MRV
        best = -1; best_n = N + 1
        for i, d in enumerate(dom):
            n = d.bit_count()
            if n > 1 and n < best_n:
                best_n = n; best = i
                if n == 2:
                    break
        if best == -1:
            return dom
        d = dom[best]
        # try values
        v = 1
        while v <= N:
            if d >> v & 1:
                nd = dom[:]
                nd[best] = 1 << v
                res = search(nd)
                if res is not None:
                    return res
            v += 1
        return None

    sol = search(dom[:])
    out = []
    for r in range(N):
        row = []
        for c in range(N):
            d = sol[r * N + c]
            row.append(str(d.bit_length() - 1))
        out.append(' '.join(row))
    return out

def solve_text(text):
    it = iter(text.split())
    try:
        t = int(next(it))
    except StopIteration:
        return ''
    lines = []
    for _ in range(t):
        N = int(next(it)); K = int(next(it))
        grid = [[int(next(it)) for _ in range(N)] for _ in range(N)]
        cons = [(int(next(it)), int(next(it)), int(next(it)), int(next(it))) for _ in range(K)]
        lines.extend(solve_one(N, grid, cons))
    return '\n'.join(lines) + ('\n' if lines else '')

def main():
    inp = None; outp = None
    if len(sys.argv) > 1:
        inp = sys.argv[1]
        if len(sys.argv) > 2:
            outp = sys.argv[2]
    elif os.path.isdir('/input'):
        names = os.listdir('/input')
        if names:
            name = names[0]
            inp = os.path.join('/input', name)
            os.makedirs('/output', exist_ok=True)
            base = name.rsplit('.', 1)[0] if '.' in name else name
            outp = os.path.join('/output', base + '.out')
    if inp:
        with open(inp, 'r') as f:
            data = f.read()
    else:
        data = sys.stdin.read()
    result = solve_text(data)
    if outp:
        with open(outp, 'w') as f:
            f.write(result)
        try:
            os.chmod(outp, 0o644)
        except OSError:
            pass
    else:
        sys.stdout.write(result)

if __name__ == '__main__':
    main()
