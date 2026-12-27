import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    p = rng.random()
    return ([[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)],)


EDGE = [([[1]],), ([[0]],), ([[1, 1], [1, 1]],), ([[0, 0], [0, 0]],), ([[0, 1], [0, 0]],)]


def big():
    import random
    r = random.Random(1162)
    corner = [[0] * 100 for _ in range(100)]
    corner[0][0] = 1
    return [(corner,), ([[1 if r.random() < 0.05 else 0 for _ in range(100)] for _ in range(100)],)]


run(__file__, method="maxDistance", gen=gen, edge=EDGE, big=big)
