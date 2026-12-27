import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abcd") for _ in range(rng.randint(1, 12))),)


def big():
    import random, string
    r = random.Random(1647)
    same = "".join(c * 3846 for c in string.ascii_lowercase)       # 26 letters with equal counts, about 10^5 chars
    return [("".join(r.choice(string.ascii_lowercase) for _ in range(10 ** 5)),), (same,)]


run(__file__, method="minDeletions", gen=gen, edge=[("a",), ("abcabc",), ("aab",)], big=big)
