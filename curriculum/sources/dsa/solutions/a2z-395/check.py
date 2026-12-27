import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    base = "".join(rng.choice("ab") for _ in range(rng.randint(0, 4)))
    return ([base + "".join(rng.choice("ab") for _ in range(rng.randint(0, 3))) for _ in range(rng.randint(1, 5))],)


def big():
    return [(["a" * 199 + c for c in "bcdefghijk" * 20],)]


run(__file__, method="longestCommonPrefix", gen=gen, edge=[(["ab", ""],), (["abc"],)], big=big)
