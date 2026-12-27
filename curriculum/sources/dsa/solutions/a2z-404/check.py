import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, min(9, 15)),)


def big():
    return [(9,)]


run(__file__, method="pattern12", gen=gen, edge=[(1,), (2,), (9,)], big=big)
