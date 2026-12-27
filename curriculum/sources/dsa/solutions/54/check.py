import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.randint(-9, 9) for _ in range(n)] for _ in range(m)],)


EDGE = [([[1]],), ([[1, 2, 3]],), ([[1], [2], [3]],), ([[1, 2], [3, 4], [5, 6]],), ([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]],),
        ([[i * 10 + j for j in range(10)] for i in range(10)],)]


def big():
    return [([[i * 10 + j for j in range(10)] for i in range(10)],), ([[j for j in range(10)] for _ in range(3)],)]


run(__file__, method="spiralOrder", gen=gen, edge=EDGE, big=big)
