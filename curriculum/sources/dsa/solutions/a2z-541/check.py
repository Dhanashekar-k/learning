import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 6) for _ in range(rng.randint(1, 7))], [rng.randint(1, 6) for _ in range(rng.randint(0, 7))])


def big():
    import random
    r = random.Random(455)
    return [([r.randint(1, 10 ** 9) for _ in range(3 * 10 ** 4)], [r.randint(1, 10 ** 9) for _ in range(3 * 10 ** 4)])]


run(__file__, method="findContentChildren", gen=gen, edge=[([5], []), ([1, 1], [1])], big=big)
