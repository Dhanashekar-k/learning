import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(1, 14))),)


def big():
    import random
    r = random.Random(1915)
    n = 10 ** 5
    return [("".join(r.choice("abcdefghij") for _ in range(n)),), ("a" * n,)]


run(__file__, method="wonderfulSubstrings", gen=gen, edge=[("a",), ("abcd",), ("aaaa",)], big=big, limit=2.0)
