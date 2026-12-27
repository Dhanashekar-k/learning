import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    return ([sorted(rng.sample(range(n), rng.randint(0, min(3, n)))) for _ in range(n)],)


def big():
    import random
    r = random.Random(802)
    n = 10 ** 4
    g = [sorted(set(r.randrange(n) for _ in range(4))) for _ in range(n)]
    chain = [[i + 1] for i in range(n - 1)] + [[]]
    return [(g,), (chain,)]


run(__file__, method="eventualSafeNodes", gen=gen, edge=[([[]],), ([[0]],)], big=big)
