import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, m):
    parts = [rng.choice("TF")]
    for _ in range(m - 1):
        parts += [rng.choice("&|^"), rng.choice("TF")]
    return ("".join(parts),)


def gen(rng):
    return make(rng, rng.randint(1, 7))


def big():
    import random
    r = random.Random(276)
    return [make(r, 100), ("T" + "^T" * 99,)]


run(__file__, method="evaluateExp", gen=gen, edge=[("T",), ("F",), ("F&T&F",)], big=big, limit=3.0)
