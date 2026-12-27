import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 5) for _ in range(rng.randint(2, 10))],)


def big():
    import random
    r = random.Random(43)
    return [([r.randint(1, 10 ** 5) for _ in range(10 ** 5)],), ([7] * 10 ** 5,)]


run(__file__, method="getSecondLargest", gen=gen, edge=[([10, 10, 10],), ([10, 5, 10],), ([3, 9],)], big=big)
