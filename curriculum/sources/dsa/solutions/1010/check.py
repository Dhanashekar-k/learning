import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 130) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(1010)
    return [([r.randint(1, 500) for _ in range(6 * 10 ** 4)],), ([60] * (6 * 10 ** 4),)]


run(__file__, method="numPairsDivisibleBy60", gen=gen, edge=[([1],), ([30, 30],), ([60, 60, 60],)], big=big)
