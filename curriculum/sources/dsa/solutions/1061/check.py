import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    L = rng.randint(1, 6)
    s1 = "".join(rng.choice("abcdef") for _ in range(L))
    s2 = "".join(rng.choice("abcdef") for _ in range(L))
    return (s1, s2, "".join(rng.choice("abcdefgh") for _ in range(rng.randint(1, 8))))


def big():
    import random, string
    r = random.Random(1061)
    s = lambda k: "".join(r.choice(string.ascii_lowercase) for _ in range(k))
    return [(s(1000), s(1000), s(1000)), ("bcdefghijklmnopqrstuvwxyz" * 40, "abcdefghijklmnopqrstuvwxy" * 40, s(1000))]


run(__file__, method="smallestEquivalentString", gen=gen, edge=[("a", "b", "c"), ("a", "a", "a"), ("abc", "bca", "cab")], big=big)
