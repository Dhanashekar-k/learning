import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(tuple(sorted(s)) for s in out)


def gen(rng):
    return (rng.sample(range(-10, 11), rng.randint(1, 8)),)


EDGE = [([0],), ([10],), ([-10, 10],)]


def big():
    return [(list(range(-5, 5)),)]


run(__file__, method="subsets", gen=gen, edge=EDGE, big=big, norm=norm)
