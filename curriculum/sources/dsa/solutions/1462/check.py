import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def dag(rng, n, m):
    perm = list(range(n))
    rng.shuffle(perm)
    s = set()
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a < b:
            s.add((perm[a], perm[b]))
    return [list(e) for e in s]


def gen(rng):
    n = rng.randint(2, 7)
    qs = [[a, b] for a, b in (rng.sample(range(n), 2) for _ in range(rng.randint(1, 6)))]
    return (n, dag(rng, n, rng.randint(0, 2 * n)), qs)


def big():
    import random
    r = random.Random(1462)
    qs = [r.sample(range(100), 2) for _ in range(10 ** 4)]
    chain = [[i, i + 1] for i in range(99)]
    return [(100, dag(r, 100, 3000), qs), (100, chain, qs)]


run(__file__, method="checkIfPrerequisite", gen=gen, edge=[(2, [], [[0, 1]]), (2, [[1, 0]], [[1, 0], [0, 1]])], big=big)
