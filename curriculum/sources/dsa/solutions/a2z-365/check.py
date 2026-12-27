import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 5000),)


def big():
    return [(999999999989,), (10 ** 12,), (999983 * 999979,)]


run(__file__, method="isPrime", gen=gen, edge=[(1,), (2,), (25,)], big=big, limit=3.0)
