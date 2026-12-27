import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


_M = [[0]]


def knows(a, b):
    return _M[a][b] == 1


def call(sol, args):
    global _M
    _M = args[0]
    return sol.findCelebrity(len(_M))


def make(rng, n):
    M = [[0 if i == j else rng.randint(0, 1) for j in range(n)] for i in range(n)]
    if rng.random() < 0.5:
        c = rng.randrange(n)
        for i in range(n):
            if i != c:
                M[i][c], M[c][i] = 1, 0
    return (M,)


def gen(rng):
    return make(rng, rng.randint(2, 6))


def big():
    import random
    return [make(random.Random(277), 100)]


run(__file__, method="findCelebrity", gen=gen, edge=[([[0, 1], [1, 0]],), ([[0, 0], [1, 0]],)], big=big, call=call, ns={"knows": knows}, from_loop=lambda kw: (kw["M"],))
