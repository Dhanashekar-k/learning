import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.choice([0, 0, 1, 1, 2, 3]) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(55)
    return [([1] * 10 ** 4,), ([10 ** 5] + [0] * (10 ** 4 - 1),), ([r.choice([0, 1, 2]) for _ in range(10 ** 4)],),
            ([2] * 9998 + [0, 0],)]


run(__file__, method="canJump", gen=gen, edge=[([0],), ([0, 1],), ([2, 0, 0],), ([1, 0, 1],)], big=big)
