import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    a = list(args[0])
    assert sol.merge(a, args[1], list(args[2]), args[3]) is None
    return a


def gen(rng):
    m, n = rng.randint(0, 5), rng.randint(0, 5)
    if m + n == 0:
        m = 1
    a = sorted(rng.randint(0, 9) for _ in range(m)) + [0] * n
    b = sorted(rng.randint(0, 9) for _ in range(n))
    return (a, m, b, n)


def big():
    import random
    r = random.Random(88)
    a = sorted(r.randint(-10 ** 9, 10 ** 9) for _ in range(200))
    b = sorted(r.randint(-10 ** 9, 10 ** 9) for _ in range(200))
    return [(a + [0] * 200, 200, b, 200)]


run(__file__, method="merge", gen=gen, edge=[([0], 0, [1], 1), ([1], 1, [], 0)], big=big, call=call)
