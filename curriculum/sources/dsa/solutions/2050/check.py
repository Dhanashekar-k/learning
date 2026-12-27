import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def dag(rng, n, m):
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    s = set()
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a < b:
            s.add((perm[a], perm[b]))
    return [list(e) for e in s]


def gen(rng):
    n = rng.randint(1, 8)
    return (n, dag(rng, n, rng.randint(0, 2 * n)), [rng.randint(1, 9) for _ in range(n)])


def big():
    import random
    r = random.Random(2050)
    n = 5 * 10 ** 4
    chain = [[i, i + 1] for i in range(1, n)]
    return [(n, dag(r, n, 10 ** 5)[:5 * 10 ** 4], [r.randint(1, 10 ** 4) for _ in range(n)]),
            (n, chain, [r.randint(1, 10 ** 4) for _ in range(n)])]


run(__file__, method="minimumTime", gen=gen, edge=[(1, [], [7]), (3, [], [1, 2, 3])], big=big)
