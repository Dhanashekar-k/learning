import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 5) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(907)
    return [([r.randint(1, 3 * 10 ** 4) for _ in range(3 * 10 ** 4)],), ([7] * (3 * 10 ** 4),)]


run(__file__, method="sumSubarrayMins", gen=gen, edge=[([5],), ([2, 2, 2],)], big=big)
