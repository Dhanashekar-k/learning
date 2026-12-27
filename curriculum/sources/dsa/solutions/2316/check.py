import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    edges = set()
    for _ in range(rng.randint(0, n)):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    return (n, [list(e) for e in edges])


EDGE = [(1, []), (4, []), (4, [[0, 1], [2, 3]]), (3, [[0, 1], [1, 2]])]


def big():
    import random
    r = random.Random(2316)
    n = 10 ** 5
    edges = set()
    while len(edges) < 2 * 10 ** 5 // 3:
        a, b = r.randrange(n), r.randrange(n)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    return [(n, [list(e) for e in edges]), (n, []), (n, [[i, i + 1] for i in range(n - 1)])]


run(__file__, method="countPairs", gen=gen, edge=EDGE, big=big)
