import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(0, 1) for _ in range(n)],)


EDGE = [([0],), ([1],), ([0, 1],), ([1, 1, 1],), ([0, 0, 1, 1, 0, 1],), ([1, 0, 0, 0],)]


def big():
    import random
    r = random.Random(137)
    n = 10 ** 5
    return [([r.randint(0, 1) for _ in range(n)],), ([0, 1] * (n // 2),), ([1] * n,), ([0] * (n // 2) + [1] * (n // 2),)]


run(__file__, method="findMaxLength", gen=gen, edge=EDGE, big=big)
