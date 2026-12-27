import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, n):
    a = list(range(1, n + 1))
    m = rng.randint(1, n)
    r = rng.choice([v for v in range(1, n + 1) if v != m])
    a[a.index(m)] = r
    rng.shuffle(a)
    return (a,)


def gen(rng):
    return make(rng, rng.randint(2, 10))


def big():
    import random
    return [make(random.Random(21), 10 ** 6)]


run(__file__, method="findTwoElement", gen=gen, edge=[([2, 2],), ([1, 1],), ([1, 2, 2],)], big=big)
