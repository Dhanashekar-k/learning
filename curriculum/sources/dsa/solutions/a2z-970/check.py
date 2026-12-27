import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    num = str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(n - 1)) if n > 1 else str(rng.randint(0, 9))
    return (num, rng.randint(1, len(num)))


def big():
    import random
    r = random.Random(402)
    s = "9" + "".join(r.choice("0123456789") for _ in range(10 ** 5 - 1))
    return [(s, 50000), ("1" * 10 ** 5, 3)]


run(__file__, method="removeKdigits", gen=gen, edge=[("10", 2), ("10200", 1), ("9", 1)], big=big)
