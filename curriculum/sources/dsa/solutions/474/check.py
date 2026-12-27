import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    strs = ["".join(rng.choice("01") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 9))]
    return (strs, rng.randint(1, 5), rng.randint(0, 5))


def big():
    import random
    r = random.Random(474)
    strs = ["".join(r.choice("01") for _ in range(r.randint(1, 6))) for _ in range(600)]
    return [(strs, 100, 100)]


run(__file__, method="findMaxForm", gen=gen, edge=[(["111"], 1, 1), (["0", "0", "1"], 2, 0)], big=big, limit=8.0)
