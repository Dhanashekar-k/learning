import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("01") for _ in range(rng.randint(3, 12))),)


def big():
    import random
    r = random.Random(2222)
    n = 10 ** 5
    return [("".join(r.choice("01") for _ in range(n)),), ("01" * (n // 2),)]


run(__file__, method="numberOfWays", gen=gen, edge=[("010",), ("000",), ("11100",)], big=big)
