import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(-12, 12) for _ in range(n)],)


EDGE = [([1],), ([0, 0],), ([1, 2],), ([-10 ** 9, 10 ** 9],), ([-10 ** 9, 10 ** 9, -10 ** 9],), ([5, 5, 5, 5],)]


def big():
    import random
    r = random.Random(17)
    n = 10 ** 5
    distinct = r.sample(range(-10 ** 9, 10 ** 9), n)
    return [(distinct,), (distinct[:-1] + [distinct[0]],), (list(range(n)),)]


run(__file__, method="containsDuplicate", gen=gen, edge=EDGE, big=big)
