import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 1) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(485)
    return [([r.randint(0, 1) for _ in range(10 ** 5)],), ([1] * 10 ** 5,)]


run(__file__, method="findMaxConsecutiveOnes", gen=gen, edge=[([0, 0],), ([1, 1, 1],)], big=big)
