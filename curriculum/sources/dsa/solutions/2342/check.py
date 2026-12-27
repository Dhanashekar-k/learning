import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 60) for _ in range(rng.randint(1, 8))],)


EDGE = [([5],), ([5, 5],), ([10, 12, 19, 14],), ([10 ** 9, 1],), ([999999999, 999999999],), ([1, 10, 100],)]


def big():
    import random
    r = random.Random(2342)
    return [([r.randint(1, 10 ** 9) for _ in range(10 ** 5)],), ([10 ** 9] * 10 ** 5,)]


run(__file__, method="maximumSum", gen=gen, edge=EDGE, big=big)
