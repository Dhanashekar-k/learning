import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(x):
    return sorted(sorted(q) for q in x)


def gen(rng):
    return ([rng.randint(-3, 3) for _ in range(rng.randint(1, 9))], rng.randint(-4, 4))


def big():
    import random
    r = random.Random(18)
    return [([r.randint(-50, 50) for _ in range(200)], 7), ([2] * 200, 8)]


run(__file__, method="fourSum", gen=gen, edge=[([2, 2, 2, 2, 2], 8), ([1, 2, 3], 6)], big=big, norm=norm, limit=3.0)
