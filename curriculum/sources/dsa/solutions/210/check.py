import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def accept(args, out, ref):
    n, pre = args
    if ref == []:
        return out == []
    if not isinstance(out, list) or sorted(out) != list(range(n)):
        return False
    pos = {c: i for i, c in enumerate(out)}
    return all(pos[b] < pos[a] for a, b in pre)


def gen(rng):
    n = rng.randint(1, 7)
    pairs = set()
    for _ in range(rng.randint(0, 9)):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            pairs.add((a, b))
    return (n, [list(p) for p in pairs])


EDGE = [(1, []), (3, []), (2, [[1, 0], [0, 1]]), (4, [[1, 0], [2, 0], [3, 1], [3, 2]])]


def big():
    import random
    r = random.Random(210)
    n = 2000
    order = list(range(n))
    r.shuffle(order)
    dag = set()
    while len(dag) < 20000:
        i, j = sorted(r.sample(range(n), 2))
        dag.add((order[j], order[i]))
    chain = [[i + 1, i] for i in range(n - 1)]
    return [(n, [list(p) for p in dag]), (n, chain), (n, chain + [[0, n - 1]])]


run(__file__, method="findOrder", gen=gen, edge=EDGE, big=big, validate=accept)
