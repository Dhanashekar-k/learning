import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 5)
    red = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 5))]
    blue = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 5))]
    return (n, red, blue)


def big():
    import random
    r = random.Random(1129)
    n = 100
    return [(n, [[r.randrange(n), r.randrange(n)] for _ in range(400)], [[r.randrange(n), r.randrange(n)] for _ in range(400)]),
            (n, [[i, i + 1] for i in range(0, n - 1, 2)], [[i, i + 1] for i in range(1, n - 1, 2)])]


run(__file__, method="shortestAlternatingPaths", gen=gen, edge=[(1, [], []), (3, [[0, 1], [1, 2]], [])], big=big)
