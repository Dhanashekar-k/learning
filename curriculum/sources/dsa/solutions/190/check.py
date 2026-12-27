import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.choice([rng.randint(0, 2 ** 32 - 1), rng.randint(0, 255), 1 << rng.randint(0, 31)]),)


run(__file__, method="reverseBits", gen=gen, edge=[(0,), (1,), (2 ** 31,), (2 ** 32 - 1,)], big=lambda: [(2 ** 32 - 2,)])
