import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    return ([rng.randint(1, 20) for _ in range(n)], rng.randint(1, n + 1))


def big():
    import random
    r = random.Random(74)
    return [([r.randint(1, 10 ** 5) for _ in range(10 ** 4)], 500)]


run(__file__, method="findPages", gen=gen, edge=[([15, 17, 20], 5), ([5, 5, 5], 3)], big=big)
