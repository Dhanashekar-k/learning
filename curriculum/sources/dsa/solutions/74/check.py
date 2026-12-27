import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 4)
    vals = sorted(rng.sample(range(-20, 21), m * n))
    return ([vals[i * n:(i + 1) * n] for i in range(m)], rng.randint(-21, 21))


EDGE = [([[1]], 1), ([[1]], 0), ([[1, 3]], 3), ([[1], [3]], 2), ([[1, 3, 5, 7], [10, 11, 16, 20]], 8), ([[-10 ** 4, 10 ** 4]], 10 ** 4)]


def big():
    m = [[i * 100 + j for j in range(100)] for i in range(100)]
    return [(m, 9999), (m, -1), (m, 5050)]


run(__file__, method="searchMatrix", gen=gen, edge=EDGE, big=big)
