import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(0, 8), rng.randint(0, 8), rng.randint(1, 4)] for _ in range(rng.randint(1, 7))],)


EDGE = [([[1, 1, 1]],), ([[0, 0, 2], [0, 2, 1]],), ([[0, 0, 1], [0, 2, 1]],), ([[100000, 100000, 100000], [1, 1, 1]],)]


def big():
    import random
    r = random.Random(2101)
    rnd = [[r.randint(1, 10 ** 5), r.randint(1, 10 ** 5), r.randint(1, 3 * 10 ** 4)] for _ in range(100)]
    chain = [[i * 10, 0, 10] for i in range(100)]
    return [(rnd,), (chain,), ([[0, 0, 10 ** 5]] * 100,)]


run(__file__, method="maximumDetonation", gen=gen, edge=EDGE, big=big)
