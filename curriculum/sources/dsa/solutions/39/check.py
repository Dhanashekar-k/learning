import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(tuple(sorted(c)) for c in out)


def gen(rng):
    return (rng.sample(range(2, 12), rng.randint(1, 5)), rng.randint(1, 20))


EDGE = [([2], 1), ([3], 9), ([5, 10], 3), ([2, 40], 40), ([7], 7)]


def big():
    return [(list(range(2, 32)), 40), ([2, 3, 5, 7, 11, 13], 40)]


run(__file__, method="combinationSum", gen=gen, edge=EDGE, big=big, norm=norm)
