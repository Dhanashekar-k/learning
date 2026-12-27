import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    edges = [[a, b] for a in range(n) for b in range(a + 1, n) if rng.random() < 0.4]
    return (n, edges, rng.randint(1, 3))


def big():
    n = 14
    edges = [[a, b] for a in range(n) for b in range(a + 1, n) if (a + b) % 3]
    return [(n, edges, 4)]


run(__file__, method="graphColoring", gen=gen, edge=[(3, [], 1), (2, [[0, 1]], 1)], big=big, limit=4.0)
