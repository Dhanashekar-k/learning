import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("ab") for _ in range(rng.randint(1, 8))), "".join(rng.choice("abc") for _ in range(rng.randint(1, 8))))


def big():
    import random
    r = random.Random(309)
    a = "".join(r.choice("ab") for _ in range(1000))
    return [(a, a[200:700] + "".join(r.choice("ab") for _ in range(500)))]


run(__file__, method="longestCommonSubstr", gen=gen, edge=[("a", "b"), ("aaaa", "aa")], big=big, limit=3.0)
