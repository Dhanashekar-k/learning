import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-4, 4) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(152)
    a = [r.choice([-2, -1, 1, 2, 0]) for _ in range(2 * 10 ** 4)]   # zeros keep products bounded
    return [(a,), ([-1] * (2 * 10 ** 4),)]


run(__file__, method="maxProduct", gen=gen, edge=[([-2],), ([0],), ([-2, 0, -1],), ([-1, -2, -3, 0],)], big=big)
