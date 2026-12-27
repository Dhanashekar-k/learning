import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 20),)


run(__file__, method="climbStairs", gen=gen, edge=[(1,), (2,), (3,)], big=lambda: [(45,)])
