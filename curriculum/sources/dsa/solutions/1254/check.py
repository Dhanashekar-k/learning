import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.random()
    return ([[0 if rng.random() < p else 1 for _ in range(n)] for _ in range(m)],)


EDGE = [([[1]],), ([[0]],), ([[1, 1, 1], [1, 0, 1], [1, 1, 1]],), ([[0] * 4 for _ in range(4)],)]


def big():
    import random
    r = random.Random(1254)
    framed = [[1 if i in (0, 99) or j in (0, 99) else 0 for j in range(100)] for i in range(100)]
    return [([[0 if r.random() < 0.5 else 1 for _ in range(100)] for _ in range(100)],), (framed,),
            ([[0 if (i % 2 and j % 2) else 1 for j in range(100)] for i in range(100)],)]


run(__file__, method="closedIsland", gen=gen, edge=EDGE, big=big)
