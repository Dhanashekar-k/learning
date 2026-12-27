import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 10) for _ in range(rng.randint(2, 8))],)


def big():
    import random
    r = random.Random(327)
    return [([r.randint(1, 500) for _ in range(100)],)]


run(__file__, method="matrixMultiplication", gen=gen, edge=[([3, 4],), ([10, 20, 30],), ([40, 20, 30, 10, 30],)], big=big)
