import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def missing_input(rng, n):
    vals = list(range(n + 1))
    vals.remove(rng.randint(0, n))
    rng.shuffle(vals)
    return (vals,)


def gen(rng):
    return missing_input(rng, rng.randint(1, 12))


def big():
    import random
    r = random.Random(268)
    return [missing_input(r, 10 ** 4), (list(range(10 ** 4)),)]


run(__file__, method="missingNumber", gen=gen, edge=[([0],), ([1],), ([0, 1],)], big=big)
