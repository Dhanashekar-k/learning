import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-6, 6) for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(29)
    return [([r.randint(-10 ** 4, 10 ** 4) for _ in range(10 ** 5)],), ([-5] * 10 ** 5,)]


run(__file__, method="maxSubarraySum", gen=gen, edge=[([-1],), ([-2, -4],)], big=big)
