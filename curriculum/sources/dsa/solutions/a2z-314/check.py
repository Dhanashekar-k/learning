import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("ab") for _ in range(rng.randint(0, 7)))
    p = "".join(rng.choice("ab?*") for _ in range(rng.randint(0, 6)))
    return (s, p)


def big():
    import random
    r = random.Random(44)
    s = "".join(r.choice("ab") for _ in range(2000))
    p = "*" + "*".join(s[k:k + 3] for k in range(0, 1990, 10)) + "*"
    return [(s, p), ("a" * 2000, "*" * 1000 + "b")]


run(__file__, method="isMatch", gen=gen, edge=[("", ""), ("", "**"), ("a", "")], big=big, limit=5.0)
