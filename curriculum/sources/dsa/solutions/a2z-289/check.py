import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 30) for _ in range(rng.randint(1, 10))], rng.randint(1, 4))


def big():
    import random
    r = random.Random(289)
    return [([r.randint(0, 10 ** 4) for _ in range(2 * 10 ** 4)], 100)]


run(__file__, method="frogJump", gen=gen, edge=[([5], 1), ([1, 100, 1], 1)], big=big, limit=3.0)
