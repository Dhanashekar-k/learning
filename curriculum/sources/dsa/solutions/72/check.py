import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
    b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
    return (a, b)


def big():
    import random, string
    r = random.Random(72)
    s = lambda k: "".join(r.choice(string.ascii_lowercase[:5]) for _ in range(k))
    return [(s(500), s(500)), ("", s(500)), ("a" * 500, "b" * 500)]


run(__file__, method="minDistance", gen=gen, edge=[("", ""), ("", "a"), ("a", ""), ("ab", "ba")], big=big, limit=2.0)
