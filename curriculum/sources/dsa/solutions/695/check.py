import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.random()
    return ([[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(m)],)


EDGE = [([[0]],), ([[1]],), ([[1, 0], [0, 1]],), ([[1] * 5 for _ in range(5)],)]


def big():
    import random
    r = random.Random(695)
    snake = [[1 if (i % 4 != 1 or j == 49) and (i % 4 != 3 or j == 0) else 0 for j in range(50)] for i in range(50)]
    return [([[1 if r.random() < 0.6 else 0 for _ in range(50)] for _ in range(50)],), (snake,), ([[1] * 50 for _ in range(50)],)]


run(__file__, method="maxAreaOfIsland", gen=gen, edge=EDGE, big=big)
