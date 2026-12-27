import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 4), [rng.randint(0, 9) for _ in range(rng.randint(1, 10))])


def big():
    import random
    r = random.Random(188)
    return [(100, [r.randint(0, 1000) for _ in range(1000)]), (499, [r.randint(0, 1000) for _ in range(1000)])]


run(__file__, method="maxProfit", gen=gen, edge=[(1, [1]), (3, [1, 2, 1, 2, 1, 2, 1, 2])], big=big)
