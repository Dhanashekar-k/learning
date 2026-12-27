import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-3, 3) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(605)
    return [([r.randint(-1000, 1000) for _ in range(10 ** 5)],), ([1, -1] * 50000,)]


run(__file__, method="maxLen", gen=gen, edge=[([0],), ([2, 10, 4],)], big=big)
