import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 5) for _ in range(rng.randint(1, 10))], rng.randint(0, 15))


def big():
    import random
    r = random.Random(318)
    return [([r.randint(0, 1000) for _ in range(1000)], 1000)]


run(__file__, method="perfectSum", gen=gen, edge=[([0, 0, 1], 1), ([5], 3), ([0], 0)], big=big)
