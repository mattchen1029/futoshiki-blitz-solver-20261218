"""Fast exact Futoshiki solver.

Domains are bitmasks (bit v set means value v is still possible).  A work
queue propagates every shrinkage: a singleton value leaves its row and
column, and each inequality a < b trims a below b's largest remaining
value and b above a's smallest remaining value.  Hidden singles in rows
and columns are assigned as well.  Search branches on the open cell with
the fewest remaining values (MRV), copying the small domain list.
"""
import os

# Peers/units depend only on n; a batch holds many puzzles of one size.
_GEOMETRY = {}


def geometry(n):
    got = _GEOMETRY.get(n)
    if got is None:
        peers = []
        for r in range(n):
            for c in range(n):
                p = [r * n + cc for cc in range(n) if cc != c]
                p += [rr * n + c for rr in range(n) if rr != r]
                peers.append(p)
        units = [[r * n + c for c in range(n)] for r in range(n)]
        units += [[r * n + c for r in range(n)] for c in range(n)]
        got = (peers, units)
        _GEOMETRY[n] = got
    return got


def solve_one(n, grid, ineq):
    cells = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    peers, units = geometry(n)
    # less[i]: cells that must be greater than i; greater[i]: must be smaller
    less = [[] for _ in range(cells)]
    greater = [[] for _ in range(cells)]
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)

    # Longest inequality chains give static bounds: a cell below k others
    # in a chain is at most n-k, above k others at least k+1.
    up = [0] * cells    # longest chain of "must be greater" above cell
    down = [0] * cells  # longest chain of "must be smaller" below cell
    for _ in range(cells):
        changed = False
        for a, b in ineq:
            if up[a] < up[b] + 1:
                up[a] = up[b] + 1
                changed = True
            if down[b] < down[a] + 1:
                down[b] = down[a] + 1
                changed = True
        if not changed:
            break

    dom0 = []
    for i, v in enumerate(grid):
        if v:
            dom0.append(1 << v)
        else:
            lo = down[i] + 1
            hi = n - up[i]
            dom0.append(full & (~0 << lo) & ((1 << (hi + 1)) - 1))

    def propagate(dom, queue):
        inq = bytearray(cells)
        q = []  # stack: order does not matter, pop() is cheapest
        for i in queue:
            if not inq[i]:
                inq[i] = 1
                q.append(i)
        while True:
            while q:
                i = q.pop()
                inq[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton: leave row and column
                    nd_bit = ~d
                    for p in peers[i]:
                        if dom[p] & d:
                            dom[p] &= nd_bit
                            if dom[p] == 0:
                                return False
                            if not inq[p]:
                                inq[p] = 1
                                q.append(p)
                # i < b  =>  b > min(i)
                lo = (d & -d).bit_length() - 1
                keep_above = ~0 << (lo + 1)
                for b in less[i]:
                    nd = dom[b] & keep_above
                    if nd != dom[b]:
                        if nd == 0:
                            return False
                        dom[b] = nd
                        if not inq[b]:
                            inq[b] = 1
                            q.append(b)
                # a < i  =>  a < max(i)
                hi = d.bit_length() - 1
                keep_below = (1 << hi) - 1
                for a in greater[i]:
                    nd = dom[a] & keep_below
                    if nd != dom[a]:
                        if nd == 0:
                            return False
                        dom[a] = nd
                        if not inq[a]:
                            inq[a] = 1
                            q.append(a)
            # Hidden singles: a value that fits in only one cell of a unit.
            progressed = False
            for unit in units:
                seen_once = 0
                seen_twice = 0
                for i in unit:
                    d = dom[i]
                    seen_twice |= seen_once & d
                    seen_once |= d
                if seen_once != full:
                    return False
                singles = seen_once & ~seen_twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                progressed = True
                                if not inq[i]:
                                    inq[i] = 1
                                    q.append(i)
                            break
            if not progressed:
                return True

    def search(dom):
        # MRV: open cell with fewest candidates.
        best = -1
        best_count = n + 1
        for i, d in enumerate(dom):
            cnt = d.bit_count()
            if 1 < cnt < best_count:
                best_count = cnt
                best = i
                if cnt == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, (best,)):
                solved = search(child)
                if solved is not None:
                    return solved
        return None

    if not propagate(dom0, range(cells)):
        return None
    solved = search(dom0)
    return [d.bit_length() - 1 for d in solved]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, ineq)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
