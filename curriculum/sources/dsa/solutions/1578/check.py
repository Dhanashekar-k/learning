import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 11)
    return ("".join(rng.choice("ab") for _ in range(n)), [rng.randint(1, 9) for _ in range(n)])


def big():
    import random
    r = random.Random(1578)
    n = 10 ** 5
    return [("".join(r.choice("ab") for _ in range(n)), [r.randint(1, 10 ** 4) for _ in range(n)]),
            ("a" * n, [r.randint(1, 10 ** 4) for _ in range(n)])]


run(__file__, method="minCost", gen=gen, edge=[("a", [5]), ("abc", [1, 2, 3]), ("aaaa", [3, 1, 4, 2])], big=big)
