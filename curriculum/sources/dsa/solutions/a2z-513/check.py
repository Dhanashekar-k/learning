import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    pts = list({(rng.randint(0, 3), rng.randint(0, 3)) for _ in range(rng.randint(1, 8))})
    return ([list(p) for p in pts],)


def big():
    import random
    r = random.Random(947)
    pts = list({(r.randint(0, 10 ** 4), r.randint(0, 10 ** 4)) for _ in range(1000)})
    line = [[0, i] for i in range(1000)]
    return [([list(p) for p in pts],), (line,)]


run(__file__, method="removeStones", gen=gen, edge=[([[0, 0]],), ([[0, 0], [1, 1]],)], big=big)
