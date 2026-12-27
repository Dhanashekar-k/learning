import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    mat = [[rng.choice([0, 1, 1]) for _ in range(n)] for _ in range(m)]
    mat[rng.randrange(m)][rng.randrange(n)] = 0
    return (mat,)


EDGE = [([[0]],), ([[1, 0]],), ([[1] * 6 for _ in range(5)] + [[1] * 5 + [0]],), ([[0] * 4 for _ in range(4)],)]


def big():
    import random
    r = random.Random(542)
    one_zero = [[1] * 100 for _ in range(100)]
    one_zero[0][0] = 0
    rnd = [[0 if r.random() < 0.1 else 1 for _ in range(100)] for _ in range(100)]
    rnd[50][50] = 0
    return [(one_zero,), (rnd,), ([[0] + [1] * 9999],)]


run(__file__, method="updateMatrix", gen=gen, edge=EDGE, big=big)
