import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    edges = set()
    for _ in range(rng.randint(0, n + 2)):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    return (n, [list(e) for e in edges], rng.randrange(n), rng.randrange(n))


EDGE = [(1, [], 0, 0), (2, [], 0, 1), (2, [[0, 1]], 1, 0), (4, [[0, 1], [2, 3]], 0, 3)]


def big():
    import random
    r = random.Random(1971)
    n = 2 * 10 ** 5
    chain = [[i, i + 1] for i in range(n - 1)]
    edges = set()
    while len(edges) < n:
        a, b = r.randrange(n), r.randrange(n)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    return [(n, chain, 0, n - 1), (n, [list(e) for e in edges], 0, n - 1), (n, chain[:n // 2] + chain[n // 2 + 1:], 0, n - 1)]


run(__file__, method="validPath", gen=gen, edge=EDGE, big=big)
