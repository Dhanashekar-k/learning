import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    n, edges = args
    if ref == [-1]:
        return out == [-1]
    if out == [-1] or out[0] != ref[0] or out[1] != 1 or out[-1] != n:
        return False
    w = {}
    for a, b, c in edges:
        for x, y in ((a, b), (b, a)):
            w[(x, y)] = min(w.get((x, y), c), c)
    p = out[1:]
    if len(set(p)) != len(p):
        return False
    total = 0
    for x, y in zip(p, p[1:]):
        if (x, y) not in w:
            return False
        total += w[(x, y)]
    return total == out[0]


def gen(rng):
    n = rng.randint(1, 6)
    edges = []
    for _ in range(rng.randint(0, 9)):
        a, b = rng.randint(1, n), rng.randint(1, n)
        if a != b:
            edges.append([a, b, rng.randint(1, 5)])
    return (n, edges)


def big():
    import random
    r = random.Random(526)
    n = 10 ** 5
    edges = [[i, i + 1, r.randint(1, 100)] for i in range(1, n)] + [[r.randint(1, n), r.randint(1, n), r.randint(1, 10 ** 4)] for _ in range(n)]
    edges = [e for e in edges if e[0] != e[1]]
    return [(n, edges)]


run(__file__, method="shortestPath", gen=gen, edge=[(1, []), (2, [])], big=big, validate=valid, limit=3.0)
