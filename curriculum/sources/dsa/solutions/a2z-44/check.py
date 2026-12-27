import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, n):
    m = rng.randint(0, n)
    a = [v for v in range(n + 1) if v != m]
    rng.shuffle(a)
    return (a,)


def gen(rng):
    return make(rng, rng.randint(1, 10))


def big():
    import random
    return [make(random.Random(44), 10 ** 5)]


run(__file__, method="missingNumber", gen=gen, edge=[([1],), ([0],), ([0, 1],)], big=big)
