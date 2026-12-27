import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 8)))
    if rng.random() < 0.5:
        k = rng.randrange(len(s))
        g = s[k:] + s[:k]
    else:
        g = "".join(rng.choice("ab") for _ in range(len(s) + rng.choice([0, 0, -1, 1]) or 1))
    return (s, g)


def big():
    s = "a" * 99 + "b"
    return [(s, "a" * 50 + "b" + "a" * 49), (s, "a" * 100)]


run(__file__, method="rotateString", gen=gen, edge=[("a", "a"), ("aa", "a"), ("ab", "ba")], big=big)
