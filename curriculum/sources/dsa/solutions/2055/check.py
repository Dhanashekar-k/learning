import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    s = "".join(rng.choice("**|") for _ in range(n))
    qs = []
    for _ in range(rng.randint(1, 5)):
        l = rng.randrange(n)
        qs.append([l, rng.randint(l, n - 1)])
    return (s, qs)


EDGE = [("*", [[0, 0]]), ("|", [[0, 0]]), ("||", [[0, 1], [0, 0], [1, 1]]), ("***", [[0, 2]]), ("|*|*|", [[0, 4], [1, 3], [2, 2]])]


def big():
    import random
    r = random.Random(421)
    n = 10 ** 5
    s = "".join(r.choice("***|") for _ in range(n))
    qs = []
    for _ in range(10 ** 5):
        l = r.randrange(n)
        qs.append([l, r.randint(l, n - 1)])
    return [(s, qs), ("|" + "*" * (n - 2) + "|", [[0, n - 1]] * 10 ** 5)]


run(__file__, method="platesBetweenCandles", gen=gen, edge=EDGE, big=big)
