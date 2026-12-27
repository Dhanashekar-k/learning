import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.choice([rng.randint(1, 3000), 6, 28, 496, 8128]),)


def big():
    return [(999999999989,), (8589869056,), (10 ** 12,)]


run(__file__, method="isPerfectNumber", gen=gen, edge=[(1,), (6,)], big=big, limit=3.0)
