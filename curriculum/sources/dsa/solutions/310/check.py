import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def rand_tree(rng, n):
    return [[i, rng.randrange(i)] for i in range(1, n)]


def gen(rng):
    n = rng.randint(1, 9)
    return (n, rand_tree(rng, n))


def big():
    import random
    r = random.Random(310)
    n = 2 * 10 ** 4
    return [(n, rand_tree(r, n)), (n, [[i, i + 1] for i in range(n - 1)])]


run(__file__, method="findMinHeightTrees", gen=gen, edge=[(1, []), (2, [[0, 1]])], big=big, norm=sorted)
