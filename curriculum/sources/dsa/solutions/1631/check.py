import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.randint(1, 9) for _ in range(n)] for _ in range(m)],)


EDGE = [([[5]],), ([[1, 10]],), ([[1], [1000000]],), ([[1, 1, 1], [9, 9, 1], [1, 1, 1]],)]


def big():
    import random
    r = random.Random(1631)
    return [([[r.randint(1, 10 ** 6) for _ in range(100)] for _ in range(100)],), ([[(i * 37 + j * 91) % 1000 + 1 for j in range(100)] for i in range(100)],)]


run(__file__, method="minimumEffortPath", gen=gen, edge=EDGE, big=big)
