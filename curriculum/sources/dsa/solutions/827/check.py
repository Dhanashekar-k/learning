import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def rand_grid(rng, n, m, p=0.5):
    return [[1 if rng.random() < p else 0 for _ in range(m)] for _ in range(n)]


def gen(rng):
    n = rng.randint(1, 5)
    return (rand_grid(rng, n, n, rng.random()),)


def big():
    import random
    r = random.Random(827)
    n = 500
    return [(rand_grid(r, n, n),), ([[(i + j) % 2 for j in range(n)] for i in range(n)],), ([[1] * n for _ in range(n)],)]


run(__file__, method="largestIsland", gen=gen, edge=[([[0]],), ([[1]],)], big=big, limit=4.0)
