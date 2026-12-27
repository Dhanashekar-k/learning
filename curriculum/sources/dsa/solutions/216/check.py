import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(2, 9), rng.randint(1, 60))


EDGE = [(2, 3), (2, 17), (9, 45), (9, 44), (5, 60)]


def big():
    return [(4, 20), (5, 25), (3, 15)]


run(__file__, method="combinationSum3", gen=gen, edge=EDGE, big=big, norm=lambda out: sorted(map(tuple, out)))
