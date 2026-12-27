import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    k, rows, cols = args
    if ref == []:
        return out == []
    if not isinstance(out, list) or len(out) != k or any(len(r) != k for r in out):
        return False
    where = {}
    for i, r in enumerate(out):
        for j, v in enumerate(r):
            if v:
                if v in where or not 1 <= v <= k:
                    return False
                where[v] = (i, j)
    if len(where) != k:
        return False
    return all(where[a][0] < where[b][0] for a, b in rows) and all(where[a][1] < where[b][1] for a, b in cols)


def conds(rng, k, m):
    return [rng.sample(range(1, k + 1), 2) for _ in range(m)]


def gen(rng):
    k = rng.randint(2, 4)
    return (k, conds(rng, k, rng.randint(0, 4)), conds(rng, k, rng.randint(0, 4)))


def dag_conds(rng, k, m):
    perm = list(range(1, k + 1))
    rng.shuffle(perm)
    out = []
    for _ in range(m):
        a, b = sorted(rng.sample(range(k), 2))
        out.append([perm[a], perm[b]])
    return out


def big():
    import random
    r = random.Random(2392)
    return [(400, dag_conds(r, 400, 10 ** 4), dag_conds(r, 400, 10 ** 4)), (400, dag_conds(r, 400, 10 ** 4), conds(r, 400, 10 ** 4))]


run(__file__, method="buildMatrix", gen=gen, edge=[(2, [], []), (2, [[1, 2], [2, 1]], [])], big=big, validate=valid)
