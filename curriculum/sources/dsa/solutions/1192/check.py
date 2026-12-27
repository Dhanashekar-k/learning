import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def connected(rng, n, extra):
    s = set()
    for v in range(1, n):
        s.add((rng.randrange(v), v))
    for _ in range(extra):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s.add((min(a, b), max(a, b)))
    edges = [list(e) for e in s]
    rng.shuffle(edges)
    return edges


def gen(rng):
    n = rng.randint(2, 8)
    return (n, connected(rng, n, rng.randint(0, n)))


def norm(out):
    return sorted(sorted(e) for e in out)


def big():
    import random
    r = random.Random(1192)
    n = 10 ** 5
    return [(n, connected(r, n, 0)), (n, [[i, i + 1] for i in range(n - 1)]), (n, connected(r, n, 2 * 10 ** 4))]


run(__file__, method="criticalConnections", gen=gen, edge=[(2, [[0, 1]]), (3, [[0, 1], [1, 2], [2, 0]])], big=big, norm=norm, limit=2.0)
