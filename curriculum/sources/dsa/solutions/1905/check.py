import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    g1 = [[1 if rng.random() < 0.7 else 0 for _ in range(n)] for _ in range(m)]
    g2 = [[1 if rng.random() < 0.5 else 0 for _ in range(n)] for _ in range(m)]
    return (g1, g2)


EDGE = [([[1]], [[1]]), ([[0]], [[1]]), ([[1, 1]], [[0, 0]]), ([[1, 0, 1]], [[1, 1, 1]])]


def big():
    import random
    r = random.Random(1905)
    g1 = [[1 if r.random() < 0.8 else 0 for _ in range(500)] for _ in range(500)]
    g2 = [[1 if r.random() < 0.55 else 0 for _ in range(500)] for _ in range(500)]
    full = [[1] * 500 for _ in range(500)]
    return [(g1, g2), (full, [row[:] for row in full])]


run(__file__, method="countSubIslands", gen=gen, edge=EDGE, big=big)
