import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    if rng.random() < 0.5:                        # random tree, sometimes perturbed
        edges = [[rng.randrange(v), v] for v in range(1, n)]
        if edges and rng.random() < 0.4:
            edges.pop(rng.randrange(len(edges)))
        if n > 2 and rng.random() < 0.3:
            a, b = rng.sample(range(n), 2)
            if [min(a, b), max(a, b)] not in [sorted(e) for e in edges]:
                edges.append([a, b])
    else:
        s = set()
        for _ in range(rng.randint(0, n)):
            a, b = rng.randrange(n), rng.randrange(n)
            if a != b:
                s.add((min(a, b), max(a, b)))
        edges = [list(e) for e in s]
    rng.shuffle(edges)
    return (n, edges)


EDGE = [(1, []), (2, []), (2, [[0, 1]]), (3, [[0, 1], [1, 2], [2, 0]]), (4, [[0, 1], [2, 3], [1, 2]])]


def big():
    import random
    r = random.Random(261)
    tree_edges = [[r.randrange(v), v] for v in range(1, 2000)]
    return [(2000, tree_edges), (2000, tree_edges[:-1] + [[0, tree_edges[-1][0] or 1]]), (2000, [[i, i + 1] for i in range(1999)])]


run(__file__, method="validTree", gen=gen, edge=EDGE, big=big)
