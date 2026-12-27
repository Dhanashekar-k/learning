import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    V = rng.randint(1, 7)
    edges = []
    for _ in range(rng.randint(0, 10)):
        a, b = rng.randrange(V), rng.randrange(V)
        if a != b:
            edges.append([a, b, rng.randint(0, 9)])
    return (V, edges, rng.randrange(V))


def big():
    import random
    r = random.Random(520)
    V = 2000
    edges = [[i, i + 1, r.randint(0, 1000)] for i in range(V - 1)] + [[r.randrange(V), r.randrange(V), r.randint(0, 1000)] for _ in range(10 ** 5)]
    return [(V, edges, 0)]


run(__file__, method="dijkstra", gen=gen, edge=[(1, [], 0), (3, [], 0)], big=big, limit=3.0)
