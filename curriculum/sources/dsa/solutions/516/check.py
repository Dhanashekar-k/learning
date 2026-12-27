import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(1, 12))),)


def big():
    import random, string
    r = random.Random(516)
    return [("".join(r.choice(string.ascii_lowercase) for _ in range(1000)),), ("a" * 1000,)]


run(__file__, method="longestPalindromeSubseq", gen=gen, edge=[("a",), ("ab",), ("aa",)], big=big, limit=3.0)
