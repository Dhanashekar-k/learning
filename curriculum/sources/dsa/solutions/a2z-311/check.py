import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ("".join(rng.choice("abc") for _ in range(rng.randint(1, 6))), "".join(rng.choice("abc") for _ in range(rng.randint(1, 6))))


def big():
    import random
    r = random.Random(583)
    return [("".join(r.choice("abcd") for _ in range(500)), "".join(r.choice("abcd") for _ in range(500)))]


run(__file__, method="minDistance", gen=gen, edge=[("a", "a"), ("a", "b")], big=big)
