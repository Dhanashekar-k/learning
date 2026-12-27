import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(3, 6)
    edges = []
    for _ in range(rng.randint(0, 10)):
        a, b = rng.sample(range(n), 2)
        edges.append([a, b, rng.randint(1, 9)])
    s1, s2, d = rng.sample(range(n), 3)
    return (n, edges, s1, s2, d)


def big():
    import random
    r = random.Random(2203)
    n = 10 ** 5
    edges = [[i, i + 1, r.randint(1, 100)] for i in range(n - 1)] + [[r.randrange(n), r.randrange(n), r.randint(1, 10 ** 5)] for _ in range(n)]
    edges = [e for e in edges if e[0] != e[1]]
    return [(n, edges, 0, 1, n - 1)]


run(__file__, method="minimumWeight", gen=gen, edge=[(3, [[0, 1, 1], [2, 1, 1]], 0, 1, 2)], big=big, limit=4.0)
