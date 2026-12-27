import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def graph(rng, n, m, zero=0.1):
    s = set()
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s.add((min(a, b), max(a, b)))
    edges = [list(e) for e in s]
    probs = [0.0 if rng.random() < zero else round(rng.random(), 4) for _ in edges]
    return edges, probs


def gen(rng):
    n = rng.randint(2, 7)
    edges, probs = graph(rng, n, rng.randint(0, 2 * n))
    a, b = rng.sample(range(n), 2)
    return (n, edges, probs, a, b)


def close(args, out, ref):
    return abs(out - ref) <= 1e-9


EDGE = [(2, [], [], 0, 1), (2, [[0, 1]], [1.0], 1, 0), (3, [[0, 1], [1, 2]], [0.0, 1.0], 0, 2)]


def big():
    import random
    r = random.Random(1514)
    edges, probs = graph(r, 10000, 20000, zero=0.0)
    chain = [[i, i + 1] for i in range(9999)]
    return [(10000, edges, probs, 0, 9999), (10000, chain, [0.9999] * 9999, 0, 9999)]


run(__file__, method="maxProbability", gen=gen, edge=EDGE, big=big, validate=close)
