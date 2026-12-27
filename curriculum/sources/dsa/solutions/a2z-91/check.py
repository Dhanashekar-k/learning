import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    if rng.random() < 0.5:
        x = rng.randint(1, 8)
        return (n, x ** n)
    return (n, rng.randint(1, 3000))


def big():
    return [(30, 10 ** 9), (2, 999950884), (1, 10 ** 9)]


run(__file__, method="nthRoot", gen=gen, edge=[(1, 14), (5, 1), (4, 69)], big=big)
