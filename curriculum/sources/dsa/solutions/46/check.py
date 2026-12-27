import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(map(tuple, out))


def gen(rng):
    return (rng.sample(range(-10, 11), rng.randint(1, 5)),)


EDGE = [([1],), ([-10, 10],), ([3, 1, 2],)]


def big():
    return [([4, -2, 7, 0, 9, -10],)]


run(__file__, method="permute", gen=gen, edge=EDGE, big=big, norm=norm)
