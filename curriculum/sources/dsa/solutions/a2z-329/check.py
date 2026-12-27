import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 12))),)


def big():
    import random, string
    r = random.Random(132)
    return [("".join(r.choice(string.ascii_lowercase) for _ in range(2000)),), ("a" * 2000,), ("ab" * 1000,)]


run(__file__, method="minCut", gen=gen, edge=[("a",), ("ab",), ("racecar",)], big=big, limit=3.0)
