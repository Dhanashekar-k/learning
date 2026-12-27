import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = [rng.randint(0, 5) for _ in range(rng.randint(1, 10))]
    return (sorted(a) if rng.random() < 0.5 else a,)


def big():
    return [(list(range(10 ** 5)),), (list(range(10 ** 5 - 1)) + [-1],)]


run(__file__, method="arraySortedOrNot", gen=gen, edge=[([5],), ([1, 2, 2, 3],)], big=big)
