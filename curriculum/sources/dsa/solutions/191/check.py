import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.choice([rng.randint(1, 2 ** 31 - 1), rng.randint(1, 64), 1 << rng.randint(0, 30)]),)


run(__file__, method="hammingWeight", gen=gen, edge=[(1,), (128,), (2 ** 31 - 1,)], big=lambda: [(2 ** 31 - 1,)])
