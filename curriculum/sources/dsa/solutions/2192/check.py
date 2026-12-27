import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def dag(rng, n, m):
    perm = list(range(n))
    rng.shuffle(perm)                             # random labels, edges respect the hidden order
    s = set()
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a < b:
            s.add((perm[a], perm[b]))
    edges = [list(e) for e in s]
    rng.shuffle(edges)
    return edges


def gen(rng):
    n = rng.randint(1, 8)
    return (n, dag(rng, n, rng.randint(0, 2 * n)))


EDGE = [(1, []), (3, []), (3, [[2, 1], [1, 0]]), (4, [[0, 1], [1, 3], [0, 2], [2, 3]])]


def big():
    import random
    r = random.Random(2192)
    chain = list(range(1000))
    r.shuffle(chain)
    return [(1000, dag(r, 1000, 4000)[:2000]), (1000, [[chain[i], chain[i + 1]] for i in range(999)])]


run(__file__, method="getAncestors", gen=gen, edge=EDGE, big=big)
