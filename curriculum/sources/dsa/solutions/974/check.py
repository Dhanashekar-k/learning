import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-6, 6) for _ in range(rng.randint(1, 10))], rng.randint(2, 6))


def big():
    import random
    r = random.Random(974)
    return [([r.randint(-10 ** 4, 10 ** 4) for _ in range(3 * 10 ** 4)], 97), ([0] * (3 * 10 ** 4), 2)]


run(__file__, method="subarraysDivByK", gen=gen, edge=[([5], 9), ([3, 3, 3], 3)], big=big)
