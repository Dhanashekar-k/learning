import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(3, 12))),)


def big():
    import random, string
    r = random.Random(1930)
    return [("".join(r.choice(string.ascii_lowercase) for _ in range(10 ** 5)),), ("a" * 10 ** 5,)]


run(__file__, method="countPalindromicSubsequence", gen=gen, edge=[("aaa",), ("adc",)], big=big)
