import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.random()
    return ([[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(m)],)


EDGE = [([[1]],), ([[0]],), ([[0, 0, 0], [0, 1, 0], [0, 0, 0]],), ([[1] * 5 for _ in range(5)],)]


def big():
    import random
    r = random.Random(1020)
    framed = [[0 if i in (0, 499) or j in (0, 499) else 1 for j in range(500)] for i in range(500)]
    return [([[1 if r.random() < 0.55 else 0 for _ in range(500)] for _ in range(500)],), (framed,), ([[1] * 500 for _ in range(500)],)]


run(__file__, method="numEnclaves", gen=gen, edge=EDGE, big=big)
