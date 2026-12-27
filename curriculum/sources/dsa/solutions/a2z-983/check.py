import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("{}") for _ in range(rng.randint(1, 10))),)


def big():
    import random
    r = random.Random(983)
    return [("".join(r.choice("{}") for _ in range(10 ** 5)),), ("}" * 50001 + "{" * 49999,)]


run(__file__, method="countMinReversals", gen=gen, edge=[("{{{",), ("}{",), ("{{}}",)], big=big)
