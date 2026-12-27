import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 200),)


def big():
    return [(10 ** 9,)]


run(__file__, method="sumOfNaturals", gen=gen, edge=[(0,), (1,), (100,)], big=big)
