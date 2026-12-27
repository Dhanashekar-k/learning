import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 9),)


def big():
    return [(200,)]


run(__file__, method="getMoneyAmount", gen=gen, edge=[(1,), (2,)], big=big, limit=3.0)
