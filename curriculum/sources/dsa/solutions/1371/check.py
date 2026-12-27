import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("aebx") for _ in range(rng.randint(1, 14))),)


def big():
    import random, string
    r = random.Random(1371)
    n = 5 * 10 ** 5
    return [("".join(r.choice(string.ascii_lowercase) for _ in range(n)),), ("b" * n,), ("aeiou" * (n // 5),)]


run(__file__, method="findTheLongestSubstring", gen=gen, edge=[("a",), ("aa",), ("aeiou",), ("b",)], big=big, limit=2.0)
