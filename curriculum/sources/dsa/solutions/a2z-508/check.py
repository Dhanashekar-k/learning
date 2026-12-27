import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    edges = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 10))]
    edges = [e for e in edges if e[0] != e[1]]
    return (n, edges, rng.randrange(n))


def big():
    import random
    r = random.Random(508)
    n = 10 ** 5
    edges = [[i, i + 1] for i in range(n - 1)] + [[r.randrange(n), r.randrange(n)] for _ in range(10 ** 5)]
    edges = [e for e in edges if e[0] != e[1]]
    return [(n, edges, 0)]


run(__file__, method="shortestPath", gen=gen, edge=[(1, [], 0), (3, [], 1)], big=big)
