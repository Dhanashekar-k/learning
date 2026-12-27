import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = "".join(rng.choice("abc") for _ in range(rng.randint(1, 8)))
    b = "".join(rng.choice("abc") for _ in range(rng.randint(1, 8)))
    return (a, b)


def big():
    import random, string
    r = random.Random(1143)
    s = lambda k: "".join(r.choice(string.ascii_lowercase[:6]) for _ in range(k))
    return [(s(1000), s(1000)), ("a" * 1000, "a" * 1000)]


run(__file__, method="longestCommonSubsequence", gen=gen, edge=[("a", "a"), ("a", "b"), ("abc", "cba")], big=big, limit=3.0)
