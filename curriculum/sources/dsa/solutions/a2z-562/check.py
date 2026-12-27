import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 7) for _ in range(rng.randint(1, 10))], rng.randint(0, 7))


def big():
    import random
    r = random.Random(562)
    return [([r.randint(0, 10 ** 5) for _ in range(10 ** 5)], 12345), ([0] * 10 ** 5, 0)]


run(__file__, method="subarrayXor", gen=gen, edge=[([1, 1, 1], 0), ([3], 1)], big=big)
