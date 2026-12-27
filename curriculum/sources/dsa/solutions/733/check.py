import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    img = [[rng.randint(0, 2) for _ in range(n)] for _ in range(m)]
    return (img, rng.randrange(m), rng.randrange(n), rng.randint(0, 2))


EDGE = [([[1]], 0, 0, 1), ([[1]], 0, 0, 5), ([[0, 1], [1, 0]], 0, 0, 3), ([[2, 2], [2, 2]], 1, 1, 2)]


def big():
    snake = [[1 if (r % 4 != 1 or c == 49) and (r % 4 != 3 or c == 0) else 0 for c in range(50)] for r in range(50)]
    return [([[0] * 50 for _ in range(50)], 25, 25, 65535), (snake, 0, 0, 9)]


run(__file__, method="floodFill", gen=gen, edge=EDGE, big=big)
