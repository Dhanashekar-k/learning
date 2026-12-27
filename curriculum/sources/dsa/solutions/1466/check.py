import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def tree_roads(rng, n):
    roads = []
    for v in range(1, n):
        u = rng.randrange(v)
        roads.append([u, v] if rng.random() < 0.5 else [v, u])
    labels = list(range(n))
    rng.shuffle(labels)
    return [[labels[a], labels[b]] for a, b in roads]


def gen(rng):
    n = rng.randint(2, 9)
    return (n, tree_roads(rng, n))


EDGE = [(2, [[0, 1]]), (2, [[1, 0]]), (4, [[0, 1], [1, 2], [2, 3]]), (4, [[3, 2], [2, 1], [1, 0]])]


def big():
    import random
    r = random.Random(1466)
    n = 5 * 10 ** 4
    return [(n, tree_roads(r, n)), (n, [[i, i + 1] for i in range(n - 1)]), (n, [[0, i] for i in range(1, n)])]


run(__file__, method="minReorder", gen=gen, edge=EDGE, big=big)
