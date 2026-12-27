import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(3, 12))),)


def big():
    import random
    r = random.Random(1358)
    return [("".join(r.choice("abc") for _ in range(5 * 10 ** 4)),), ("a" * 49998 + "bc",)]


run(__file__, method="numberOfSubstrings", gen=gen, edge=[("abc",), ("aabb",)], big=big)
