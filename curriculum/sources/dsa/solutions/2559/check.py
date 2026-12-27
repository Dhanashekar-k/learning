import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    words = ["".join(rng.choice("abe") for _ in range(rng.randint(1, 3))) for _ in range(n)]
    qs = []
    for _ in range(rng.randint(1, 4)):
        l = rng.randrange(n)
        qs.append([l, rng.randint(l, n - 1)])
    return (words, qs)


def big():
    import random
    r = random.Random(2559)
    n = 10 ** 5
    words = ["".join(r.choice("abcde") for _ in range(r.randint(1, 40))) for _ in range(n)]
    qs = []
    for _ in range(n):
        l = r.randrange(n)
        qs.append([l, r.randint(l, n - 1)])
    return [(words, qs)]


run(__file__, method="vowelStrings", gen=gen, edge=[(["xyz"], [[0, 0]]), (["a"], [[0, 0]])], big=big, limit=2.0)
