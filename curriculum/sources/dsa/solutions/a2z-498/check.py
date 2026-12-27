import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    V = rng.randint(1, 7)
    return (V, [[rng.randrange(V), rng.randrange(V)] for _ in range(rng.randint(0, 10))])


def big():
    import random
    r = random.Random(498)
    V = 10 ** 5
    edges = [[i, (i + 1) % V] for i in range(V)] + [[r.randrange(V), r.randrange(V)] for _ in range(10 ** 5)]
    chain = [[i, i + 1] for i in range(V - 1)]
    return [(V, edges), (V, chain)]


run(__file__, method="kosaraju", gen=gen, edge=[(1, []), (1, [[0, 0]])], big=big, limit=3.0)
