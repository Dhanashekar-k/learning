import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    return ([[rng.randint(-9, 9) for _ in range(r + 1)] for r in range(n)],)


def big():
    import random
    r = random.Random(120)
    return [([[r.randint(-10 ** 4, 10 ** 4) for _ in range(i + 1)] for i in range(200)],)]


run(__file__, method="minimumTotal", gen=gen, edge=[([[-10]],)], big=big)
