import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    spells = [rng.randint(1, 8) for _ in range(rng.randint(1, 6))]
    potions = [rng.randint(1, 8) for _ in range(rng.randint(1, 6))]
    return (spells, potions, rng.randint(1, 70))


EDGE = [([1], [1], 1), ([1], [1], 2), ([10 ** 5], [10 ** 5], 10 ** 10), ([3, 1, 2], [8, 5, 8], 16), ([7], [1, 2, 3], 7)]


def big():
    import random
    r = random.Random(281)
    n = 10 ** 5
    sp = [r.randint(1, 10 ** 5) for _ in range(n)]
    po = [r.randint(1, 10 ** 5) for _ in range(n)]
    return [(sp, po, 10 ** 9), (sp, po, 10 ** 10), (sp, po, 1)]


run(__file__, method="successfulPairs", gen=gen, edge=EDGE, big=big)
