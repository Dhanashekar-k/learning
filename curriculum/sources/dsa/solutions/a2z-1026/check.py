import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 10))),)


def big():
    import random
    r = random.Random(1026)
    return [("".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1000)),), ("a" * 1000,)]


run(__file__, method="countDistinctSubstring", gen=gen, edge=[("a",), ("aaa",)], big=big, limit=3.0)
