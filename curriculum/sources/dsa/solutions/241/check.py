import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    parts = [str(rng.randint(0, 20))]
    for _ in range(rng.randint(0, 4)):
        parts += [rng.choice("+-*"), str(rng.randint(0, 20))]
    return ("".join(parts),)


def big():
    import random
    r = random.Random(241)
    parts = [str(r.randint(0, 9))]
    for _ in range(9):
        parts += [r.choice("+-*"), str(r.randint(0, 9))]
    return [("".join(parts),)]


run(__file__, method="diffWaysToCompute", gen=gen, edge=[("11",), ("1+2",)], big=big, norm=sorted)
