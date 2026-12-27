import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.choice([0, 1, 1, 2]) for _ in range(n)] for _ in range(m)],)


EDGE = [([[0]],), ([[1]],), ([[2]],), ([[2, 1, 1, 1, 1, 1, 1, 1, 1, 1]],), ([[1] * 10 for _ in range(10)],)]


def big():
    g = [[1] * 10 for _ in range(10)]
    g[0][0] = 2
    snake = [[1 if (r % 4 != 1 or c == 9) and (r % 4 != 3 or c == 0) else 0 for c in range(10)] for r in range(10)]
    snake[0][0] = 2
    return [(g,), (snake,)]


run(__file__, method="orangesRotting", gen=gen, edge=EDGE, big=big)
