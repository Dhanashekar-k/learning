import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 12))),)


def big():
    import random
    r = random.Random(647)
    return [("a" * 1000,), ("".join(r.choice("ab") for _ in range(1000)),)]


run(__file__, method="countSubstrings", gen=gen, edge=[("a",), ("abba",), ("ab",)], big=big)
