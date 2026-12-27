import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def rand_grid(rng, n, m, p=0.5):
    return [[1 if rng.random() < p else 0 for _ in range(m)] for _ in range(n)]


def gen(rng):
    return (rand_grid(rng, rng.randint(1, 5), rng.randint(1, 5), 0.45),)


def big():
    import random
    return [(rand_grid(random.Random(532), 500, 500, 0.4),)]


run(__file__, method="countDistinctIslands", gen=gen, edge=[([[0]],), ([[1, 0, 1]],)], big=big, limit=4.0)
