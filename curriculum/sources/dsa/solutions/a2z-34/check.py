import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, k):
    pos = [rng.randint(1, 9) for _ in range(k)]
    neg = [-rng.randint(1, 9) for _ in range(k)]
    a = pos + neg
    rng.shuffle(a)
    return (a,)


def gen(rng):
    return make(rng, rng.randint(1, 5))


def big():
    import random
    return [make(random.Random(2149), 10 ** 5)]


run(__file__, method="rearrangeArray", gen=gen, edge=[([-1, 1],), ([1, 2, -1, -2],)], big=big)
