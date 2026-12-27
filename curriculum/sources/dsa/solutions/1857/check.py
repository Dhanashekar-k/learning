import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    colors = "".join(rng.choice("abc") for _ in range(n))
    edges = set()
    acyclic = rng.random() < 0.7
    perm = list(range(n))
    rng.shuffle(perm)
    for _ in range(rng.randint(0, 2 * n)):
        a, b = rng.randrange(n), rng.randrange(n)
        if acyclic and a >= b:
            continue
        edges.add((perm[a], perm[b]) if acyclic else (a, b))
    return (colors, [list(e) for e in edges])


def big():
    import random, string
    r = random.Random(1857)
    n = 10 ** 5
    colors = "".join(r.choice(string.ascii_lowercase[:5]) for _ in range(n))
    perm = list(range(n))
    r.shuffle(perm)
    e = set()
    while len(e) < 10 ** 5:
        a, b = r.randrange(n), r.randrange(n)
        if a < b:
            e.add((perm[a], perm[b]))
    chain = [[i, i + 1] for i in range(n - 1)]
    return [(colors, [list(x) for x in e]), ("a" * n, chain), (colors, chain + [[n - 1, 0]])]


run(__file__, method="largestPathValue", gen=gen, edge=[("a", [[0, 0]]), ("a", []), ("ab", [[0, 1], [1, 0]])], big=big, limit=3.0)
