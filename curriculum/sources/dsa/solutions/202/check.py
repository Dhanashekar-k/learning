import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    r = rng.random()
    if r < 0.6:
        return (rng.randint(1, 1000),)
    if r < 0.9:
        return (rng.randint(1, 10 ** 6),)
    return (rng.randint(1, 2 ** 31 - 1),)


EDGE = [(k,) for k in range(1, 1000)] + [(2 ** 31 - 1,), (999999999,), (1111111,)]   # every start below 1000


def big():
    return [(2 ** 31 - 1,), (1999999999,), (2,)]


run(__file__, method="isHappy", gen=gen, edge=EDGE, big=big, n=1000)
