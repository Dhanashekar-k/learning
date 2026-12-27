import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def matrix(rng, n, p):
    m = [[0] * n for _ in range(n)]
    for i in range(n):
        m[i][i] = 1
        for j in range(i + 1, n):
            if rng.random() < p:
                m[i][j] = m[j][i] = 1
    return m


def gen(rng):
    return (matrix(rng, rng.randint(1, 8), rng.random() * 0.5),)


EDGE = [([[1]],), ([[1, 0], [0, 1]],), ([[1, 1], [1, 1]],), ([[1 if i == j or abs(i - j) == 1 else 0 for j in range(6)] for i in range(6)],)]


def big():
    import random
    r = random.Random(547)
    return [(matrix(r, 200, 0.005),), ([[1] * 200 for _ in range(200)],), ([[int(i == j) for j in range(200)] for i in range(200)],)]


run(__file__, method="findCircleNum", gen=gen, edge=EDGE, big=big)
