import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    h = "".join(rng.choice("ab") for _ in range(rng.randint(1, 14)))
    nd = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
    return (h, nd)


def big():
    import random
    r = random.Random(28)
    return [("a" * 10 ** 4, "a" * 4999 + "b"), ("a" * 9999 + "b", "a" * 5000 + "b"),
            ("".join(r.choice("ab") for _ in range(10 ** 4)), "abba" * 25)]


run(__file__, method="strStr", gen=gen, edge=[("a", "a"), ("a", "b"), ("aaa", "aaaa"), ("abab", "bab")], big=big)
