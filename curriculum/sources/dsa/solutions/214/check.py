import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(0, 12))),)


def big():
    import random
    r = random.Random(214)
    half = "a" * 25000
    return [(half + "b" + half[:-1],), ("a" * 50000,), ("".join(r.choice("ab") for _ in range(50000)),), ("ab" * 25000,)]


run(__file__, method="shortestPalindrome", gen=gen, edge=[("",), ("a",), ("ab",), ("aba",)], big=big)
