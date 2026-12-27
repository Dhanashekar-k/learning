import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    n, m, group, before = args
    if ref == []:
        return out == []
    if sorted(out) != list(range(n)):
        return False
    pos = {v: i for i, v in enumerate(out)}
    if any(pos[a] > pos[b] for b in range(n) for a in before[b]):
        return False
    seen, last = set(), None
    for v in out:
        g = group[v]
        if g == -1:
            last = None
            continue
        if g != last:
            if g in seen:
                return False
            seen.add(g)
        last = g
    return True


def gen(rng):
    n = rng.randint(1, 6)
    m = rng.randint(1, 3)
    group = [rng.randint(-1, m - 1) for _ in range(n)]
    before = [[] for _ in range(n)]
    for _ in range(rng.randint(0, n)):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b and a not in before[b]:
            before[b].append(a)
    return (n, m, group, before)


def big():
    import random
    r = random.Random(1203)
    n, m = 3 * 10 ** 4, 1000
    perm = list(range(n))
    r.shuffle(perm)
    group = [-1] * n
    for k, v in enumerate(perm):
        group[v] = k * m // n
    before = [[] for _ in range(n)]
    for k in range(1, n):
        before[perm[k]].append(perm[r.randrange(k)])
    mixed = [g if r.random() < 0.8 else -1 for g in group]
    return [(n, m, group, before), (n, m, mixed, before)]


run(__file__, method="sortItems", gen=gen, edge=[(1, 1, [-1], [[]]), (2, 1, [0, 0], [[1], [0]])], big=big, validate=valid)
