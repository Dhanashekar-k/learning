import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def rand_graph(rng, V, m):
    adj = [[] for _ in range(V)]
    seen = set()
    for _ in range(m):
        a, b = rng.randrange(V), rng.randrange(V)
        if a != b and (min(a, b), max(a, b)) not in seen:
            seen.add((min(a, b), max(a, b)))
            adj[a].append(b)
            adj[b].append(a)
    for lst in adj:
        rng.shuffle(lst)
    return adj


def gen(rng):
    V = rng.randint(1, 7)
    return (V, rand_graph(rng, V, rng.randint(0, 12)))


def big():
    import random
    r = random.Random(529)
    n = 10 ** 5
    path = [[1]] + [[i - 1, i + 1] for i in range(1, n - 1)] + [[n - 2]]
    return [(n, rand_graph(r, n, 2 * 10 ** 5)), (n, path)]


run(__file__, method="bfsAndDfs", gen=gen, edge=[(1, [[]]), (2, [[1], [0]])], big=big, limit=3.0)
