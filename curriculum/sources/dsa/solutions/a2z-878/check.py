import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(x):
    return sorted(sorted(s) for s in x)


def gen(rng):
    return (rng.sample(range(-5, 6), rng.randint(1, 6)),)


def big():
    return [(list(range(16)),)]


run(__file__, method="powerSet", gen=gen, edge=[([0],), ([-1, 5],)], big=big, norm=norm, limit=3.0)
