import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(0, 9) for _ in range(3)] for _ in range(rng.randint(1, 8))],)


def big():
    import random
    r = random.Random(292)
    return [([[r.randint(0, 100) for _ in range(3)] for _ in range(10 ** 5)],)]


run(__file__, method="maximumPoints", gen=gen, edge=[([[4, 2, 6]],)], big=big)
