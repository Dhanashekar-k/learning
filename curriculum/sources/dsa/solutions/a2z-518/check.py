import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    V = rng.randint(1, 5)
    edges = []
    for _ in range(rng.randint(0, 8)):
        if V > 1:
            a, b = rng.sample(range(V), 2)
            edges.append([a, b, rng.randint(-3, 9)])
    return (V, edges, rng.randrange(V))


def big():
    import random
    r = random.Random(518)
    V = 500
    edges = [[i, i + 1, r.randint(-5, 50)] for i in range(V - 1)] + [[a, b, r.randint(1, 100)] for a in range(V) for b in r.sample(range(V), 40) if a < b]
    return [(V, edges, 0)]


run(__file__, method="bellmanFord", gen=gen, edge=[(1, [], 0), (3, [[0, 1, 1], [1, 2, -1], [2, 0, -1]], 0)], big=big, limit=4.0)
