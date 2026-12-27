import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def tree_edges(rng, n, path=False):
    perm = list(range(n))
    rng.shuffle(perm)
    return [[perm[v - 1 if path else rng.randrange(v)], perm[v]] for v in range(1, n)]


def gen(rng):
    n = rng.randint(1, 10)
    return (n, tree_edges(rng, n))


def big():
    import random
    r = random.Random(834)
    n = 3 * 10 ** 4
    return [(n, tree_edges(r, n)), (n, tree_edges(r, n, path=True))]


run(__file__, method="sumOfDistancesInTree", gen=gen, edge=[(1, []), (2, [[1, 0]]), (4, [[0, 1], [0, 2], [0, 3]])], big=big)
