import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def perm_grid(rng, n):
    vals = list(range(n * n))
    rng.shuffle(vals)
    return [vals[i * n:(i + 1) * n] for i in range(n)]


def gen(rng):
    return (perm_grid(rng, rng.randint(1, 5)),)


EDGE = [([[0]],), ([[3, 2], [0, 1]],), ([[0, 3], [2, 1]],), ([[0, 1], [2, 3]],)]


def big():
    import random
    r = random.Random(778)
    spiral = [[i * 50 + (j if i % 2 == 0 else 49 - j) for j in range(50)] for i in range(50)]
    return [(perm_grid(r, 50),), (spiral,)]


run(__file__, method="swimInWater", gen=gen, edge=EDGE, big=big)
