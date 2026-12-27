import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 7),)


run(__file__, method="countArrangement", gen=gen, n=300, edge=[(1,), (2,), (7,)], big=lambda: [(15,), (14,)])
