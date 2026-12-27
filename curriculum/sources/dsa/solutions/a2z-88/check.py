import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = sorted(rng.randint(0, 4) for _ in range(rng.randint(1, 10)))
    k = rng.randrange(len(a))
    return (a[k:] + a[:k], rng.randint(-1, 5))


def big():
    a = list(range(5000))
    return [(a[1234:] + a[:1234], 1233), ([1] * 4999 + [2], 3)]


run(__file__, method="search", gen=gen, edge=[([1], 1), ([1, 0, 1, 1, 1], 0), ([1, 1, 1, 1], 2)], big=big)
