import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    pairs = set()
    for _ in range(rng.randint(0, 10)):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            pairs.add((a, b))
    return (n, [list(p) for p in pairs])


EDGE = [(1, []), (2, [[1, 0], [0, 1]]), (3, [[0, 1], [1, 2], [2, 0]]), (5, [[1, 0], [2, 1], [4, 3], [3, 4]])]


def big():
    import random
    r = random.Random(207)
    n = 2000
    chain = [[i + 1, i] for i in range(n - 1)]
    order = list(range(n))
    r.shuffle(order)
    dag = set()
    while len(dag) < 5000:
        i, j = sorted(r.sample(range(n), 2))
        dag.add((order[j], order[i]))
    return [(n, chain), (n, chain + [[0, n - 1]]), (n, [list(p) for p in dag])]


run(__file__, method="canFinish", gen=gen, edge=EDGE, big=big)
